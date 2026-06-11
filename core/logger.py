import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from core.config import APP_DIR

LOG_DIR = APP_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "cielo_links.log"

# Formato das mensagens
FORMATTER = logging.Formatter(
    fmt="%(asctime)s [%(levelname)-8s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)


def _build_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger  # evita duplicar handlers se importado várias vezes

    logger.setLevel(logging.DEBUG)

    # Handler de arquivo com rotação: máx 2 MB por arquivo, mantém 5 backups
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=2 * 1024 * 1024,  # 2 MB
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(FORMATTER)

    # Handler de console: só INFO pra cima (não polui o terminal com DEBUG)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(FORMATTER)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# Logger padrão da aplicação — importe este em todos os módulos
logger = _build_logger("cielo_links")