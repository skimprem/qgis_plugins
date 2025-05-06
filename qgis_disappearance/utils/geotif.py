import os
import shutil
import tempfile
import rasterio
from rasterio.windows import Window, from_bounds
from skimage.transform import resize
import numpy as np


from qgis_disappearance.logger import get_logger

logger = get_logger()

def apply_georeference(source_path, target_path, window) -> bool:
    """
    Копирует геопривязку из source_path в target_path, перезаписывая его.
    Возвращает True, если геопривязка успешно применена.
    """
    try:
        with rasterio.open(source_path) as src:
            profile = src.profile
            transform = src.transform
            crs = src.crs

        with rasterio.open(target_path) as temp:
            data = temp.read()

        bands, height, width = data.shape
        expected_h, expected_w = int(window.height), int(window.width)

        if height < expected_h or width < expected_w:
            raise ValueError(
                f"Размер sample меньше окна вставки: {height}x{width} vs {expected_h}x{expected_w}"
            )

        data = data[:, :expected_h, :expected_w]

        bands, height, width = data.shape
        logger.info("Shape of Unproc file: band %s, height %s, width %s", bands, height, width)

        shutil.copy2(target_path, target_path.replace('.tif', '_unproc.tif'))
        os.remove(target_path)

        profile.update({
            "driver": "GTiff",
            "height": data.shape[1],
            "width": data.shape[2],
            "count": data.shape[0],
            "dtype": data.dtype,
            "crs": crs,
            "transform": transform
        })

        with rasterio.open(target_path, "w", **profile) as dst:
            dst.write(data)
        
        bands, height, width = data.shape
        logger.info("Shape of Georeference file: band %s, height %s, width %s", bands, height, width)

        # Проверка: открываем файл снова и сравниваем crs/transform
        with rasterio.open(target_path) as check:
            success = check.crs == crs and check.transform == transform

        if success:
            logger.info("Georeference was apply to: %s", target_path)
        else:
            logger.warning("Georeference wasn't apply to: %s", target_path)

        return success

    except Exception as e:
        logger.exception("Georeference Error: %s", e)
        return False

def crop_geotiff_by_pixels(input_path, centroid_x, centroid_y, size_pixels, output_path=None):
    """
    Вырезает квадратный фрагмент из GeoTIFF по координатам центра и длине стороны (в пикселях).
    
    Parameters:
        input_path (str): Путь к исходному GeoTIFF.
        centroid_x (float): X-координата центра (в CRS).
        centroid_y (float): Y-координата центра (в CRS).
        size_pixels (int): Размер стороны окна (в пикселях).
        output_path (str, optional): Путь к выходному файлу. Если не указан — используется временный файл.

    Returns:
        str: Путь к вырезанному фрагменту GeoTIFF.
    """
    with rasterio.open(input_path) as src:
        # Переводим координаты центра в пиксели
        py, px = src.index(centroid_x, centroid_y)

        half_size = size_pixels // 2

        # Определяем окно в пикселях
        col_off = max(0, px - half_size)
        row_off = max(0, py - half_size)

        width = min(size_pixels, src.width - col_off)
        height = min(size_pixels, src.height - row_off)

        window = Window(col_off=col_off, row_off=row_off, width=width, height=height)
        transform = src.window_transform(window)

        # Чтение данных
        data = src.read(window=window)

        # Подготовка метаданных
        profile = src.profile
        profile.update({
            "height": height,
            "width": width,
            "transform": transform
        })

        # Определяем временный путь, если output_path не задан
        if output_path is None:
            tmp = tempfile.NamedTemporaryFile(suffix=".tif", delete=False)
            output_path = tmp.name
            tmp.close()

        # Сохраняем вырезанный фрагмент
        with rasterio.open(output_path, 'w', **profile) as dst:
            dst.write(data)
    
    bands, height, width = data.shape
    logger.info("Shape of Sample: bands %d, height %d, width %d", bands, height, width)

    return output_path, window

def insert_geotiff_fragment(original_path, sample_path, window):
    with rasterio.open(original_path, "r+") as original, rasterio.open(sample_path) as sample:
        data = sample.read()
        bands, h, w = data.shape
        expected_h, expected_w = int(window.height), int(window.width)

        if (h != expected_h) or (w != expected_w):
            logger.warning("Size of sample (%d x %d) don't equal to window size (%d x %d). Resize is doing.", w, h, expected_w, expected_h)
            resized = np.zeros((bands, expected_h, expected_w), dtype=data.dtype)
            for i in range(bands):
                resized[i] = resize(data[i], (expected_h, expected_w), preserve_range=True, anti_aliasing=True).astype(data.dtype)
            data = resized

        # Вставка данных
        original.write(data, window=window)
        logger.info("Sample inserted to file: %s", original_path)
