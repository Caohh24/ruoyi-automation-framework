
from uuid import uuid4


class ApiPostFactory:
    """API 岗位测试数据工厂"""

    @staticmethod
    def build():

        # 生成唯一标识
        suffix = uuid4().hex[:10]

        return {
            "postCode": f"api_test_{suffix}",
            "postName": f"API自动化测试岗位_{suffix}",
            "postSort": 1,
            "status": "0",
            "remark": "API自动化测试数据"
        }
