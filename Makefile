PLUGIN_NAME = qgis_disappearance
QGIS_PLUGIN_DIR = $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGIN_NAME)

install:
	pip install --user . --break-system-packages

install-dev: install uninstall-plugin
	@echo "Installing to QGIS plugin directory..."
	mkdir -p $(QGIS_PLUGIN_DIR)
	rsync -av --exclude '__pycache__' --exclude '*.pyc' $(PLUGIN_NAME)/ $(QGIS_PLUGIN_DIR)
	@echo "Done."

reinstall: install uninstall-plugin install-dev

uninstall-plugin:
	rm -rf $(QGIS_PLUGIN_DIR)

test:
	pytest tests/