
from uuid import uuid4


class ApiUserFactory:
    """API 用户测试数据工厂"""

    @staticmethod
    def build(
        dept_id=103,
        post_ids=None,
        role_ids=None
    ):
        """生成唯一的 API 用户数据"""

        suffix = uuid4().hex[:10]

        return {
            "userName": f"api_{suffix}",
            "nickName": f"接口测试用户_{suffix[:6]}",
            "password": "Test@123456",
            "deptId": dept_id,
            "sex": "1",
            "status": "0",
            "phonenumber": "",
            "email": "",
            "postIds": post_ids if post_ids is not None else [2],
            "roleIds": role_ids if role_ids is not None else [2],
            "remark": "API自动化测试数据"
        }
