
import allure
import pytest

from api.login_api import LoginApi
from api.user_api import UserApi


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.smoke
@allure.feature("登录认证接口")
@allure.story("退出登录")
def test_api_logout_and_token_invalid():

    # Session A：正常登录客户端
    login_api = LoginApi()

    # Session B：用于验证旧 Token 是否失效
    old_token_api = UserApi()

    try:

        # 1. 正常登录，获取 Token
        with allure.step("1. 用户正常登录"):

            token = login_api.login()

            assert token, "登录成功但 Token 为空"

            # 单独保存 Token，退出后仍然可以使用
            old_token = token

        # 2. 登录后访问受保护接口
        with allure.step("2. 登录后查询用户列表"):

            user_api = UserApi(
                session=login_api.session
            )

            response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 1
                }
            )

            response.raise_for_status()
            result = response.json()

            assert result.get("code") == 200, (
                f"登录后访问用户列表失败：{result}"
            )

        # 3. 调用退出登录接口
        with allure.step("3. 调用退出登录接口"):

            logout_result = login_api.logout()

            assert logout_result.get("code") == 200, (
                f"退出登录失败：{logout_result}"
            )

        # 4. 验证客户端已经清除 Authorization
        with allure.step("4. 验证客户端认证信息已清除"):

            authorization = (
                login_api.session.headers.get(
                    "Authorization"
                )
            )

            assert authorization is None, (
                f"退出后客户端仍然保存 Authorization："
                f"{authorization}"
            )

        # 5. 使用另一个 Session 重新携带旧 Token
        with allure.step("5. 使用退出前的旧 Token 访问用户列表"):

            old_token_api.session.headers.update({
                "Authorization": f"Bearer {old_token}"
            })

            response = old_token_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 1
                }
            )

            result = response.json()

        # 6. 验证服务端已经使旧 Token 失效
        with allure.step("6. 验证旧 Token 已经失效"):

            # 当前若依项目的认证失败返回 HTTP 200
            assert response.status_code == 200, (
                f"HTTP 状态码异常：{response.status_code}"
            )

            assert result.get("code") == 401, (
                f"退出后旧 Token 仍然有效：{result}"
            )

            assert "认证失败" in result.get("msg", ""), (
                f"认证失败提示不符合预期：{result}"
            )

        print("退出登录测试通过：客户端认证信息已清除，服务端旧 Token 已失效")

    finally:

        # 7. 释放两个独立 Session
        login_api.session.close()
        old_token_api.session.close()
