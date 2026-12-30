
import allure
import pytest
from uuid import uuid4

from api.login_api import LoginApi
from api.user_api import UserApi


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.smoke
def test_api_login_success():

    login_api = LoginApi()

    try:
        # 第一步：调用登录接口
        with allure.step("1. 调用若依登录接口"):
            token = login_api.login()

        # 第二步：验证 Token
        with allure.step("2. 验证登录返回 Token"):
            assert isinstance(token, str), (
                "登录返回的 Token 类型不正确"
            )

            assert token.strip(), (
                "登录成功但 Token 为空"
            )

        # 第三步：验证认证请求头
        with allure.step("3. 验证 Session 认证请求头"):
            authorization = (
                login_api.session.headers.get(
                    "Authorization"
                )
            )

            assert authorization == f"Bearer {token}", (
                "Session 中的 Authorization 与登录 Token 不一致"
            )

        # 第四步：创建共享 Session 的 UserApi
        user_api = UserApi(
            session=login_api.session
        )

        # 第五步：携带 Token 访问受保护接口
        with allure.step("4. 携带 Token 查询用户列表"):
            response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 1
                }
            )

            response.raise_for_status()

            result = response.json()

        # 第六步：验证业务响应
        with allure.step("5. 验证用户列表业务响应"):
            assert result.get("code") == 200, (
                f"用户列表查询失败：{result.get('msg')}"
            )

            assert isinstance(
                result.get("rows"), list
            ), "用户列表 rows 应该是列表"

            assert isinstance(
                result.get("total"), int
            ), "用户列表 total 应该是整数"

    finally:
        # 无论成功还是失败，都关闭 Session
        login_api.session.close()


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "case_name, username_source, password_source",
    [
        (
            "用户名不存在",
            "missing",
            "valid"
        ),
        (
            "密码错误",
            "valid",
            "wrong"
        ),
        (
            "用户名为空",
            "empty",
            "valid"
        ),
        (
            "密码为空",
            "valid",
            "empty"
        ),
    ],
    ids=[
        "username_not_exist",
        "password_wrong",
        "username_empty",
        "password_empty"
    ]
)
@allure.feature("登录认证接口")
@allure.story("登录失败场景")
@allure.title("登录失败：{case_name}")
def test_api_login_failure(
    api_user_data,
    case_name,
    username_source,
    password_source
):
    # 1. 获取 Fixture 创建的真实测试用户
    test_user = api_user_data

    # 2. 构造不同的登录用户名
    username_map = {
        "valid": test_user["userName"],
        "missing": f"not_exist_{uuid4().hex}",
        "empty": ""
    }

    # 3. 构造不同的登录密码
    password_map = {
        "valid": test_user["password"],
        "wrong": "Wrong@123456",
        "empty": ""
    }

    username = username_map[username_source]
    password = password_map[password_source]

    # 4. 创建独立的登录 Session
    login_api = LoginApi()

    try:
        # 5. 发送异常登录请求
        with allure.step(f"执行异常登录：{case_name}"):

            with pytest.raises(RuntimeError) as exc_info:

                login_api.login(
                    username=username,
                    password=password
                )

        # 6. 验证登录失败
        with allure.step("验证后端拒绝登录"):

            error_message = str(exc_info.value)

            assert "登录失败" in error_message, (
                f"异常信息不符合预期：{error_message}"
            )

        # 7. 验证失败后没有生成认证请求头
        with allure.step("验证没有获得有效 Token"):

            authorization = (
                login_api.session.headers.get(
                    "Authorization"
                )
            )

            assert authorization is None, (
                f"登录失败后不应该存在认证请求头："
                f"{authorization}"
            )

        print(
            f"{case_name}测试通过：{error_message}"
        )

    finally:
        # 8. 释放异常登录 Session
        login_api.session.close()
