
import allure
import pytest

from api.login_api import LoginApi

@pytest.mark.api
@pytest.mark.regression
@pytest.mark.smoke
def test_api_login_success():

    login_api = LoginApi()

    try:
        with allure.step("调用若依登录接口"):
            token = login_api.login()

        with allure.step("验证 Token 不为空"):
            assert token, "登录成功但 Token 为空"

        with allure.step("验证 Session 认证请求头"):
            authorization = (
                login_api.session.headers.get(
                    "Authorization"
                )
            )

            assert authorization is not None

            assert authorization.startswith("Bearer ")

    finally:
        login_api.session.close()
