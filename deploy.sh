#!/bin/bash

PLUGIN_NAME="qgis_disappearance"

echo "Deploying $PLUGIN_NAME to QGIS plugin folder..."

PLUGIN_DIR="$HOME/.local/share/QGIS/QGIS3/profiles/default/python/plugins/${PLUGIN_NAME}"

# Создаём папку, если не существует
mkdir -p "$PLUGIN_DIR"

# Копируем все файлы
rsync -av --delete "./${PLUGIN_NAME}/" "$PLUGIN_DIR/"

echo "Done. Now restart QGIS or reload the plugin."
