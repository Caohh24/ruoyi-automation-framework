"""测试环境配置。可通过环境变量覆盖，避免把真实密码提交到 GitHub。"""
import os

BASE_URL = os.getenv("RUOYI_BASE_URL", "http://localhost:8081").rstrip("/")
API_BASE_URL = os.getenv("RUOYI_API_BASE_URL", "http://localhost:8080").rstrip("/")
USERNAME = os.getenv("RUOYI_USERNAME", "admin")
PASSWORD = os.getenv("RUOYI_PASSWORD", "admin123")


# 日志级别配置
LOG_LEVEL = os.getenv(
    "RUOYI_LOG_LEVEL",
    "INFO"
).strip().upper()

if LOG_LEVEL not in ("DEBUG", "INFO", "WARNING", "ERROR"):
    raise ValueError(f"不支持的日志级别：{LOG_LEVEL}")