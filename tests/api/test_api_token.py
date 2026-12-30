
import pytest
import allure

from api.login_api import LoginApi
from api.user_api import UserApi


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "case_name, token_type",
    [
        ("不携带Token", "missing"),
        ("携带错误Token", "invalid"),
        ("携带篡改Token", "tampered"),
    ],
    ids=[
        "token_missing",
        "token_invalid",
        "token_tampered"
    ]
)
@allure.feature("登录认证接口")
@allure.story("Token异常验证")
@allure.title("Token异常测试：{case_name}")
def test_api_token_invalid(case_name, token_type):

    # 1. 创建独立的 UserApi Session
    user_api = UserApi()

    # 用于获取真实 Token 的登录对象
    login_api = None

    try:

        # 2. 根据测试场景准备 Token
        with allure.step(f"准备认证信息：{case_name}"):

            if token_type == "missing":

                # 不设置 Authorization
                assert (
                    "Authorization"
                    not in user_api.session.headers
                )

            elif token_type == "invalid":

                # 设置伪造的 Token
                user_api.session.headers.update({
                    "Authorization": "Bearer invalid-token"
                })

            elif token_type == "tampered":

                # 正常登录获取真实 Token
                login_api = LoginApi()

                token = login_api.login()

                # JWT 应该由三个部分组成
                parts = token.split(".")

                assert len(parts) == 3, (
                    "登录返回的 Token 不符合 JWT 三段结构"
                )

                # 修改签名部分
                signature = parts[2]

                modified_signature = (
                    "A" if signature[0] != "A" else "B"
                ) + signature[1:]

                parts[2] = modified_signature

                tampered_token = ".".join(parts)

                # 将篡改后的 Token 设置到独立 Session
                user_api.session.headers.update({
                    "Authorization": f"Bearer {tampered_token}"
                })

        # 3. 请求受保护的用户列表接口
        with allure.step("携带异常认证信息访问用户列表"):

            response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 1
                }
            )

            result = response.json()


        # 4. 验证身份认证失败
        with allure.step("验证后端拒绝访问"):

            # 若依当前项目的认证异常通过 HTTP 200 返回
            assert response.status_code == 200, (
                f"{case_name}：HTTP 状态码异常，"
                f"实际：{response.status_code}"
            )

            # 真正的认证失败状态保存在业务响应 code 中
            assert result.get("code") == 401, (
                f"{case_name}：预期业务 code 为 401，"
                f"实际响应：{result}"
            )

            # 验证认证失败提示
            assert "认证失败" in result.get("msg", ""), (
                f"{case_name}：认证失败提示不符合预期："
                f"{result}"
            )


        print(
            f"{case_name}测试通过："
            f"HTTP {response.status_code}，"
            f"业务响应：{result}"
        )

    finally:

        # 5. 释放独立 Session
        user_api.session.close()

        if login_api is not None:
            login_api.session.close()
