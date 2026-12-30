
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
            "username": USERNAME if username is None else username,
            "password": PASSWORD if password is None else password,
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


    def logout(self):
        """退出若依登录，并清理客户端认证请求头"""

        # 1. 调用若依退出登录接口
        response = self.post("/logout")

        # 2. 检查 HTTP 状态
        response.raise_for_status()

        # 3. 解析业务响应
        result = response.json()

        # 4. 验证退出是否成功
        if result.get("code") != 200:
            message = result.get("msg", "未知错误")
            logger.error("退出登录失败：%s", message)
            raise RuntimeError(f"退出登录失败：{message}")

        # 5. 服务端退出成功后，清除客户端认证请求头
        self.session.headers.pop(
            "Authorization",
            None
        )

        logger.info("退出登录成功，客户端 Authorization 已清除")

        return result
