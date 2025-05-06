from qgis.PyQt.QtWidgets import QDialog, QFileDialog
from .settings_dialog_ui import Ui_SettingsDialog
from qgis.core import QgsProject, QgsMapLayer, QgsRasterLayer

class SettingsDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.ui = Ui_SettingsDialog()
        self.ui.setupUi(self)

        self.ui.pushButtonBrowse.clicked.connect(self.browse_output)
        self.ui.buttonBox.accepted.connect(self.accept)
        self.ui.buttonBox.rejected.connect(self.reject)

        # Автозаполняем выпадающий список
        self.populate_raster_layers()

    def populate_raster_layers(self):
        self.ui.comboRaster.clear()
        for layer in QgsProject.instance().mapLayers().values():
            if isinstance(layer, QgsRasterLayer):
                self.ui.comboRaster.addItem(layer.name())

    def browse_output(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Сохранить маску как", "", "GeoTIFF (*.tif)")
        if filename:
            self.ui.lineEditOutput.setText(filename)

    def get_parameters(self):
        raster_layer_name = self.ui.comboRaster.currentText()
        layers = QgsProject.instance().mapLayersByName(raster_layer_name)
        raster_layer = layers[0] if layers else None

        output_path = self.ui.lineEditOutput.text()
        inside_value = 1
        outside_value = 0

        return {
            'raster_layer': raster_layer,
            'output_path': output_path,
            'inside_value': inside_value,
            'outside_value': outside_value
        }

