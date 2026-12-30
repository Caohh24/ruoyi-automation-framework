
from api.base_api import BaseApi


class PostApi(BaseApi):
    """若依岗位管理业务接口"""

    # 岗位管理接口基础路径
    POST_URL = "/system/post"

    def __init__(self, session=None):
        super().__init__(session=session)

    def get_post_list(self, params=None):
        """查询岗位列表"""

        return self.get(
            f"{self.POST_URL}/list",
            params=params or {}
        )

    def get_post_detail(self, post_id):
        """根据岗位 ID 查询岗位详情"""

        return self.get(
            f"{self.POST_URL}/{post_id}"
        )


    def add_post(self, post_data):
        """新增岗位"""

        return self.post(
            self.POST_URL,
            json=post_data
        )

    def delete_post(self, post_id):
        """删除指定岗位"""

        return self.delete(
            f"{self.POST_URL}/{post_id}"
        )


    def delete_posts(self, post_ids):
        """批量删除岗位"""

        if not post_ids:
            raise ValueError("岗位 ID 列表不能为空")

        post_ids_path = ",".join(
            str(post_id)
            for post_id in post_ids
        )

        return self.delete(
            f"{self.POST_URL}/{post_ids_path}"
        )


    def update_post(self, post_data):
        """修改岗位信息"""

        return self.put(
            self.POST_URL,
            json=post_data
        )


    def get_post_option_list(self):
        """获取岗位选择列表"""

        return self.get(
            f"{self.POST_URL}/optionselect"
        )
