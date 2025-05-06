import os
from qgis.PyQt.QtWidgets import QAction, QFileDialog
from qgis.PyQt.QtGui import QIcon
from qgis.utils import iface
from qgis.core import Qgis, QgsMessageLog
import shutil
import torch

from qgis_disappearance.ui.settings_dialog import SettingsDialog
from qgis_disappearance.tools.polygon_capture_tool import PolygonCaptureTool
from qgis_disappearance.utils.rasterize_mask import rasterize_polygon_to_mask
from qgis_disappearance.utils.memory import estimate_max_image_size_from_gpu
from qgis_disappearance.utils.layers import add_centroid_layer, add_polygon_layer
from qgis_disappearance.utils.geotif import crop_geotiff_by_pixels, apply_georeference, insert_geotiff_fragment
from qgis_disappearance.utils.lama import run_lama_external

from qgis_disappearance.logger import get_logger

logger = get_logger()


class QGISDisappearance:
    def __init__(self, iface):
        self.iface = iface
        self.canvas = iface.mapCanvas()
        self.action = None
        self.tool = None
        self.settings_dialog = None
        self.params = {}

    def initGui(self):
        icon = QIcon(':/icons/mask_icon.svg')
        self.action = QAction(icon, "Mask Builder", self.iface.mainWindow())
        self.action.triggered.connect(self.open_settings_dialog)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("&Mask Builder", self.action)

    def unload(self):
        self.iface.removePluginMenu("&Mask Builder", self.action)
        self.iface.removeToolBarIcon(self.action)

    def open_settings_dialog(self):
        self.settings_dialog = SettingsDialog()
        result = self.settings_dialog.exec_()
        if result:
            self.params = self.settings_dialog.get_parameters()
            self.start_polygon_capture()

    def start_polygon_capture(self):
        self.tool = PolygonCaptureTool(self.canvas, self.polygon_captured)
        self.canvas.setMapTool(self.tool)

    def polygon_captured(self, polygon_geom):

        free_mem, total_mem = torch.cuda.mem_get_info()
        free_mem_mb = free_mem / 1024 / 1024
        total_mem_mb = total_mem / 1024 / 1024

        max_window_size = estimate_max_image_size_from_gpu()

        raster_layer = self.params['raster_layer']
        output_path = self.params['output_path']
        inside_value = self.params['inside_value']
        outside_value = self.params['outside_value']

        logger.info("GPU memory: free %s MB from %s", free_mem_mb, total_mem_mb)

        logger.info("Max window size: %s x %s", max_window_size, max_window_size)

        # add_polygon_layer(polygon_geom, crs=raster_layer.crs())

        centroid = polygon_geom.centroid().asPoint()
        logger.info("Polygon centroid: X = %s, Y = %s", centroid.x(), centroid.y())

        # add_centroid_layer(centroid, crs=raster_layer.crs())

        raster_layer_path = raster_layer.source()

        crop_raster_layer_path, window = crop_geotiff_by_pixels(
            raster_layer_path,
            centroid_x=centroid.x(),
            centroid_y=centroid.y(),
            size_pixels=max_window_size
        )
        logger.info("Sample: %s", crop_raster_layer_path)
        iface.addRasterLayer(crop_raster_layer_path, 'Sample')

        mask_path = rasterize_polygon_to_mask(
            crop_raster_layer_path,
            polygon_geom,
            output_path=None,
            inside_value=1,
            outside_value=0
        )
        logger.info("Sample Mask: %s", mask_path)
        # iface.addRasterLayer(mask_path, 'Mask')

        inpainted_crop = crop_raster_layer_path.replace('.tif', '_inpainted.tif')
        run_lama_external(
            image_path=crop_raster_layer_path,
            mask_path=mask_path,
            output_path=inpainted_crop
        )

        apply_georeference(
            source_path=crop_raster_layer_path,
            target_path=inpainted_crop,
            window=window
        )

        logger.info("Inpainted Sample: %s", inpainted_crop)
        # iface.addRasterLayer(inpainted_crop, 'Inpainted Sample')

        shutil.copy2(raster_layer_path, output_path)

        insert_geotiff_fragment(
            original_path=output_path,
            # sample_path=crop_raster_layer_path,
            sample_path=inpainted_crop,
            window=window
        )

        logger.info("Result File: %s", output_path)
        iface.addRasterLayer(output_path, 'Result')

        # logger.info("Файл для результата: %s", inpainted_crop)
        # result.save(inpainted_crop)
        # logger.info("Результат сохранен")

        # print(f"Обработанное вырезанное: {inpainted_crop}")
        # iface.addRasterLayer(inpainted_crop, os.path.basename(inpainted_crop))

       