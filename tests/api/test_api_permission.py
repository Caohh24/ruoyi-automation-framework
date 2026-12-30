
import allure
import pytest

from api.login_api import LoginApi
from api.user_api import UserApi


@pytest.mark.api
@pytest.mark.regression
@allure.feature("登录认证接口")
@allure.story("用户接口权限控制")
def test_api_user_without_role_permission_denied(
    user_api,
    api_user_without_role
):
    # 1. 创建无角色用户的独立登录客户端
    login_api = LoginApi()

    try:

        # 2. 使用无角色用户登录
        with allure.step("1. 无角色用户正常登录"):

            token = login_api.login(
                username=api_user_without_role["userName"],
                password=api_user_without_role["password"]
            )

            assert token, "无角色用户登录成功但没有获得 Token"

        # 3. 验证用户已经完成身份认证
        with allure.step("2. 验证 Authorization 请求头"):

            authorization = (
                login_api.session.headers.get(
                    "Authorization"
                )
            )

            assert authorization == f"Bearer {token}"

        # 4. 使用管理员 Session 验证接口本身正常
        with allure.step("3. 管理员正常访问用户列表"):

            admin_response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 1
                }
            )

            admin_response.raise_for_status()
            admin_result = admin_response.json()

            assert admin_result.get("code") == 200, (
                f"管理员访问用户列表失败：{admin_result}"
            )

        # 5. 创建使用普通用户身份的 UserApi
        normal_user_api = UserApi(
            session=login_api.session
        )

        # 6. 普通用户尝试访问用户列表
        with allure.step("4. 无角色用户访问用户列表"):

            response = normal_user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 1
                }
            )

            result = response.json()

        # 7. 验证身份认证通过，但权限检查失败
        with allure.step("5. 验证用户没有访问权限"):

            assert response.status_code == 200, (
                f"HTTP 状态异常：{response.status_code}"
            )

            assert result.get("code") == 403, (
                f"预期业务 code 为 403，"
                f"实际响应：{result}"
            )

            print(
                "\n权限测试通过："
                f"用户 {api_user_without_role['userName']} "
                f"已经登录，但无法访问用户列表。"
            )

            print("后端权限提示：", result.get("msg"))

    finally:

        # 8. 先注销普通用户的登录状态
        if login_api.session.headers.get("Authorization"):
            login_api.logout()

        # 9. 释放普通用户 Session
        login_api.session.close()
