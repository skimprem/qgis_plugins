from qgis.core import (
    QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField,
    QgsProject
)
from PyQt5.QtCore import QVariant


def add_polygon_layer(polygon_geom, crs, layer_name='Polygon'):
    """
    Добавляет полигон как временный векторный слой в QGIS.
    
    Parameters:
        polygon_geom (QgsGeometry): Геометрия полигона
        crs (str): СК координат (по умолчанию 'EPSG:3857')
        layer_name (str): Название слоя
    """
    layer = QgsVectorLayer(f"Polygon?crs={crs}", layer_name, "memory")
    provider = layer.dataProvider()
    provider.addAttributes([QgsField("id", QVariant.Int)])
    layer.updateFields()

    feature = QgsFeature()
    feature.setGeometry(polygon_geom)
    feature.setAttributes([1])
    provider.addFeature(feature)

    layer.updateExtents()
    QgsProject.instance().addMapLayer(layer)

def add_centroid_layer(centroid_point, crs, layer_name='Centroid'):
    """
    Добавляет точку-центроид как временный слой в QGIS.

    Parameters:
        centroid_point (QgsPointXY): Координаты центроида
        crs (str): СК координат (по умолчанию 'EPSG:3857')
        layer_name (str): Название слоя
    """
    layer = QgsVectorLayer(f"Point?crs={crs}", layer_name, "memory")
    provider = layer.dataProvider()
    provider.addAttributes([QgsField("id", QVariant.Int)])
    layer.updateFields()

    feature = QgsFeature()
    feature.setGeometry(QgsGeometry.fromPointXY(centroid_point))
    feature.setAttributes([1])
    provider.addFeature(feature)

    layer.updateExtents()
    QgsProject.instance().addMapLayer(layer)
