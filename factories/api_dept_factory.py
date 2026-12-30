
from uuid import uuid4


class ApiDeptFactory:
    """API部门测试数据工厂"""

    @staticmethod
    def build(
            parent_id=103,
            order_num=99,
            status="0",
            dept_name=None
    ):
        """生成唯一的API部门测试数据"""

        suffix = uuid4().hex[:8]

        return {
            "parentId": parent_id,
            "deptName": (
                dept_name
                if dept_name is not None
                else f"API测试部门_{suffix}"
            ),
            "orderNum": order_num,
            "leader": "API自动化测试",
            "phone": "",
            "email": "",
            "status": status,
            "remark": "API自动化测试部门"
        }
