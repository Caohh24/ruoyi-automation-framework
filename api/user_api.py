
from api.base_api import BaseApi


class UserApi(BaseApi):
    """若依用户管理业务接口"""

    # 用户管理接口基础路径
    USER_URL = "/system/user"

    def __init__(self, session=None):
        super().__init__(session=session)

    def add_user(self, user_data):
        """新增用户"""

        return self.post(
            self.USER_URL,
            json=user_data
        )

    def get_user_list(self, params=None):
        """查询用户列表"""

        return self.get(
            f"{self.USER_URL}/list",
            params=params or {}
        )

    def get_user_detail(self, user_id):
        """查询用户详情"""

        return self.get(
            f"{self.USER_URL}/{user_id}"
        )

    def update_user(self, user_data):
        """修改用户"""

        return self.put(
            self.USER_URL,
            json=user_data
        )

    def delete_user(self, user_id):
        """删除指定用户"""

        return self.delete(
            f"{self.USER_URL}/{user_id}"
        )
