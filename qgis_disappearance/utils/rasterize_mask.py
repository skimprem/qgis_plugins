import os
import numpy as np
from osgeo import gdal, ogr, osr
import tempfile
import rasterio


# def rasterize_polygon_to_mask(raster_layer, polygon_geom, output_path, inside_value=1, outside_value=0):

#     # Получаем параметры исходного растра
#     provider = raster_layer.dataProvider()
#     extent = raster_layer.extent()
#     width = raster_layer.width()
#     height = raster_layer.height()
#     crs = raster_layer.crs()

#     # Создаём in-memory векторный слой
#     driver = ogr.GetDriverByName('Memory')
#     datasource = driver.CreateDataSource('wrk')
#     layer = datasource.CreateLayer('polygon', geom_type=ogr.wkbPolygon)

#     feature_defn = layer.GetLayerDefn()
#     feature = ogr.Feature(feature_defn)
#     geom = ogr.CreateGeometryFromWkb(polygon_geom.asWkb())
#     feature.SetGeometry(geom)
#     layer.CreateFeature(feature)

#     # Создаём растр
#     target_ds = gdal.GetDriverByName('GTiff').Create(output_path, width, height, 1, gdal.GDT_Byte)
#     target_ds.SetGeoTransform([
#         extent.xMinimum(),
#         (extent.xMaximum() - extent.xMinimum()) / width,
#         0,
#         extent.yMaximum(),
#         0,
#         -(extent.yMaximum() - extent.yMinimum()) / height,
#     ])
#     srs = osr.SpatialReference()
#     srs.ImportFromWkt(crs.toWkt())
#     target_ds.SetProjection(srs.ExportToWkt())

#     # Заполняем начально вне полигона
#     band = target_ds.GetRasterBand(1)
#     band.Fill(outside_value)

#     # Растеризуем полигон
#     gdal.RasterizeLayer(target_ds, [1], layer, burn_values=[inside_value])

#     # Закрываем файлы
#     band.FlushCache()
#     target_ds.FlushCache()
#     target_ds = None
#     datasource = None

    
def rasterize_polygon_to_mask(raster_path, polygon_geom, output_path=None, inside_value=1, outside_value=0):
    """
    Растеризует полигонную геометрию в маску по размерам и геотрансформации входного GeoTIFF файла.

    Parameters:
        raster_path (str): Путь к входному GeoTIFF файлу.
        polygon_geom (QgsGeometry): Геометрия полигона из QGIS.
        output_path (str, optional): Путь к выходной маске. Если None — используется временный файл.
        inside_value (int): Значение пикселя внутри полигона.
        outside_value (int): Значение пикселя вне полигона.

    Returns:
        str: Путь к созданной маске.
    """
    if output_path is None:
        tmp = tempfile.NamedTemporaryFile(suffix=".tif", delete=False)
        output_path = tmp.name
        tmp.close()

    with rasterio.open(raster_path) as src:
        transform = src.transform
        width = src.width
        height = src.height
        crs_wkt = src.crs.to_wkt()
        bounds = src.bounds

    # Подготовка векторного слоя в памяти
    driver = ogr.GetDriverByName('Memory')
    datasource = driver.CreateDataSource('wrk')
    layer = datasource.CreateLayer('polygon', geom_type=ogr.wkbPolygon)

    feature_defn = layer.GetLayerDefn()
    feature = ogr.Feature(feature_defn)
    geom = ogr.CreateGeometryFromWkb(polygon_geom.asWkb())
    feature.SetGeometry(geom)
    layer.CreateFeature(feature)

    # Создание выходного растра
    target_ds = gdal.GetDriverByName('GTiff').Create(output_path, width, height, 1, gdal.GDT_Byte)
    target_ds.SetGeoTransform(transform.to_gdal())
    srs = osr.SpatialReference()
    srs.ImportFromWkt(crs_wkt)
    target_ds.SetProjection(srs.ExportToWkt())

    band = target_ds.GetRasterBand(1)
    band.Fill(outside_value)

    # Растеризация полигона
    gdal.RasterizeLayer(target_ds, [1], layer, burn_values=[inside_value])

    # Очистка
    band.FlushCache()
    target_ds.FlushCache()
    target_ds = None
    datasource = None

    return output_path
