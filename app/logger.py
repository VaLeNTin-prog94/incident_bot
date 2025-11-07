from loguru import logger
from app.config import LOGS_DIR
from datetime import datetime

LOG_FILE = LOGS_DIR / f"app_{datetime.now():%Y_%m_%d}.log"
logger.add(LOG_FILE, rotation="10 MB", retention="7 days", encoding="utf-8", enqueue=True)
