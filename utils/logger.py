
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from config.settings import LOG_LEVEL


# 获取项目根目录
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# 创建日志保存目录
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# 日志文件路径
LOG_FILE = LOG_DIR / "automation.log"


def get_logger(name="ruoyi"):
    """创建并返回日志对象"""

    logger = logging.getLogger(name)

    # 设置日志级别
    logger.setLevel(LOG_LEVEL)

    # 防止日志重复输出
    logger.propagate = False

    # 防止重复添加 Handler
    if not logger.handlers:

        # 创建日志文件处理器
        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=5 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8"
        )

        file_handler.setLevel(LOG_LEVEL)

        # 设置日志格式
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(filename)s:%(lineno)d | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        file_handler.setFormatter(formatter)

        # 将处理器添加到日志对象
        logger.addHandler(file_handler)

    return logger
