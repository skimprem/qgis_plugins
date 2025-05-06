# mask_builder/logger/logger.py

import logging
from pathlib import Path

def get_logger(name="MaskBuilder"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:  # важно: добавляем обработчики только если их ещё нет
        # Консольный вывод
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        logger.addHandler(console)

        # Файл
        log_file = Path.home() / ".local/share/QGIS/QGIS3/logs/mask_builder.log"
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        file_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - [%(name)s] %(message)s"))
        logger.addHandler(file_handler)

    return logger
