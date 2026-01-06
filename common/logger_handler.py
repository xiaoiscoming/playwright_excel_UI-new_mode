from os import path
from loguru import logger
from datetime import datetime
from .get_basedir import base_dir


# 日志模块
def init_logger():
    log_name = datetime.now().strftime('%Y%m%d')

    logger.add(path.join(base_dir, 'log', f'{log_name}.log'), encoding='utf-8')
    return logger

logger = init_logger()
