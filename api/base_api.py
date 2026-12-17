
import requests

from config.settings import API_BASE_URL
from utils.logger import get_logger


logger = get_logger("api")


class BaseApi:
    """接口自动化公共请求基类"""

    def __init__(self, base_url=None, session=None):
        """
        初始化 API 请求对象

        :param base_url: 接口基础地址
        :param session: 可传入共享的 Session
        """

        self.base_url = (
            base_url or API_BASE_URL
        ).rstrip("/")

        self.session = (
            session or requests.Session()
        )

    def request(self, method, url, **kwargs):
        """统一发送 HTTP 请求"""

        # 拼接完整请求地址
        if not url.startswith(("http://", "https://")):
            url = f"{self.base_url}/{url.lstrip('/')}"

        logger.info(
            "发送接口请求：%s %s",
            method.upper(),
            url
        )

        try:
            response = self.session.request(
                method=method,
                url=url,
                timeout=kwargs.pop("timeout", 10),
                **kwargs
            )

            logger.info(
                "接口响应：%s %s",
                response.status_code,
                url
            )

            return response

        except requests.RequestException:
            logger.exception(
                "接口请求异常：%s %s",
                method.upper(),
                url
            )
            raise

    def get(self, url, **kwargs):
        """发送 GET 请求"""
        return self.request("GET", url, **kwargs)

    def post(self, url, **kwargs):
        """发送 POST 请求"""
        return self.request("POST", url, **kwargs)

    def put(self, url, **kwargs):
        """发送 PUT 请求"""
        return self.request("PUT", url, **kwargs)

    def delete(self, url, **kwargs):
        """发送 DELETE 请求"""
        return self.request("DELETE", url, **kwargs)
