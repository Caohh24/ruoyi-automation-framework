
from api.base_api import BaseApi


class RoleApi(BaseApi):
    """若依角色管理业务接口"""

    ROLE_URL = "/system/role"
    MENU_URL = "/system/menu"

    def __init__(self, session=None):
        super().__init__(session=session)

    def get_role_list(self, params=None):
        """查询角色列表"""

        return self.get(
            f"{self.ROLE_URL}/list",
            params=params or {}
        )

    def get_role_detail(self, role_id):
        """查询角色详情"""

        return self.get(
            f"{self.ROLE_URL}/{role_id}"
        )

    def get_role_option_list(self):
        """获取角色选择列表"""

        return self.get(
            f"{self.ROLE_URL}/optionselect"
        )

    def add_role(self, role_data):
        """新增角色"""

        return self.post(
            self.ROLE_URL,
            json=role_data
        )

    def update_role(self, role_data):
        """修改角色"""

        return self.put(
            self.ROLE_URL,
            json=role_data
        )

    def change_role_status(self, role_data):
        """修改角色状态"""

        return self.put(
            f"{self.ROLE_URL}/changeStatus",
            json=role_data
        )

    def update_role_data_scope(self, role_data):
        """修改角色数据权限"""

        return self.put(
            f"{self.ROLE_URL}/dataScope",
            json=role_data
        )

    def delete_role(self, role_id):
        """删除指定角色"""

        return self.delete(
            f"{self.ROLE_URL}/{role_id}"
        )

    def delete_roles(self, role_ids):
        """批量删除角色"""

        if not role_ids:
            raise ValueError("角色 ID 列表不能为空")

        role_ids_path = ",".join(
            str(role_id)
            for role_id in role_ids
        )

        return self.delete(
            f"{self.ROLE_URL}/{role_ids_path}"
        )

    def get_menu_tree(self):
        """获取系统菜单树"""

        return self.get(
            f"{self.MENU_URL}/treeselect"
        )

    def get_role_menu_tree(self, role_id):
        """获取角色菜单权限树"""

        return self.get(
            f"{self.MENU_URL}/roleMenuTreeselect/{role_id}"
        )

    def get_role_dept_tree(self, role_id):
        """获取角色部门权限树"""

        return self.get(
            f"{self.ROLE_URL}/deptTree/{role_id}"
        )

    def get_allocated_user_list(self, params=None):
        """查询已分配角色的用户"""

        return self.get(
            f"{self.ROLE_URL}/authUser/allocatedList",
            params=params or {}
        )

    def get_unallocated_user_list(self, params=None):
        """查询未分配角色的用户"""

        return self.get(
            f"{self.ROLE_URL}/authUser/unallocatedList",
            params=params or {}
        )

    def assign_users_to_role(self, role_id, user_ids):
        """批量分配用户角色"""

        return self.put(
            f"{self.ROLE_URL}/authUser/selectAll",
            params={
                "roleId": role_id,
                "userIds": user_ids
            }
        )

    def cancel_users_from_role(self, role_id, user_ids):
        """批量取消用户角色授权"""

        return self.put(
            f"{self.ROLE_URL}/authUser/cancelAll",
            params={
                "roleId": role_id,
                "userIds": user_ids
            }
        )

    def cancel_user_from_role(self, user_role_data):
        """取消单个用户的角色授权"""

        return self.put(
            f"{self.ROLE_URL}/authUser/cancel",
            json=user_role_data
        )
