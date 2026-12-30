
from uuid import uuid4


class ApiRoleFactory:
    """API 角色测试数据工厂"""

    @staticmethod
    def build(
        role_sort=99,
        data_scope="1",
        menu_ids=None,
        status="0"
    ):
        """生成唯一的 API 角色数据"""

        suffix = uuid4().hex[:8]

        return {
            "roleName": f"API测试角色_{suffix}",
            "roleKey": f"api_role_{suffix}",
            "roleSort": role_sort,
            "dataScope": data_scope,
            "menuCheckStrictly": True,
            "deptCheckStrictly": True,
            "status": status,
            "remark": "API自动化测试角色",
            "menuIds": (
                menu_ids
                if menu_ids is not None
                else []
            )
        }
