
from config.settings import USERNAME, PASSWORD

from api.base_api import BaseApi
from utils.logger import get_logger


logger = get_logger("api.login")


class LoginApi(BaseApi):
    """若依登录接口"""

    def __init__(self, session=None):
        super().__init__(session=session)

    def login(self, username=None, password=None):
        """登录若依并自动保存 Token"""

        # 1. 准备登录参数
        login_data = {
            "username": username or USERNAME,
            "password": password or PASSWORD,
            "code": "",
            "uuid": ""
        }

        # 2. 发送登录请求
        response = self.post(
            "/login",
            json=login_data
        )

        # 3. 验证 HTTP 状态
        response.raise_for_status()

        # 4. 解析响应
        result = response.json()

        # 5. 验证业务结果
        if result.get("code") != 200:
            message = result.get("msg", "未知错误")
            logger.error("登录失败：%s", message)
            raise RuntimeError(f"登录失败：{message}")

        # 6. 提取 Token
        token = result.get("token")

        if not token:
            raise RuntimeError("登录响应中没有有效 Token")

        # 7. 将 Token 保存到 Session
        self.session.headers.update({
            "Authorization": f"Bearer {token}"
        })

        logger.info("登录成功，Token 已设置到 Session")

        # 8. 返回 Token
        return token
