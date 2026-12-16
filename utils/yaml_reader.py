
from pathlib import Path

import yaml


def load_yaml(file_name):
    """读取 YAML 文件"""

    # 获取项目根目录
    project_root = Path(__file__).resolve().parents[1]

    # 拼接 YAML 文件的完整路径
    file_path = project_root / "data" / file_name

    # 检查文件是否存在
    if not file_path.exists():
        raise FileNotFoundError(
            f"YAML 文件不存在：{file_path}"
        )

    # 读取 YAML 文件
    with file_path.open(
        "r",
        encoding="utf-8"
    ) as file:
        data = yaml.safe_load(file)

    return data
