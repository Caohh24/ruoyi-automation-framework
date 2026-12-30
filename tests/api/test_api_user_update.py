import pytest
import allure
from uuid import uuid4

@pytest.mark.api
@pytest.mark.regression
@allure.feature("用户管理接口")
class TestApiUserUpdate:

    @allure.story("修改用户")
    @allure.title("API正常修改用户昵称")

    def test_api_update_user(
        self,
        user_api,
        api_user_data
    ):

        # 1. 获取Fixture创建的用户
        user_data = api_user_data

        user_id = user_data["userId"]
        username = user_data["userName"]

        # 2. 生成新的昵称
        new_nickname = (
            f"API修改_{uuid4().hex[:6]}"
        )

        # 3. 复制原始用户数据
        update_data = user_data.copy()

        # 4. 修改昵称
        update_data["nickName"] = new_nickname

        with allure.step("执行API修改用户"):

            response = user_api.update_user(
                update_data
            )

            result = response.json()

            assert response.status_code == 200

            assert result["code"] == 200, (
                f"修改用户失败：{result}"
            )

        # 5. 查询用户详情
        with allure.step("查询修改后的用户详情"):

            detail_response = (
                user_api.get_user_detail(user_id)
            )

            detail_result = detail_response.json()

            assert detail_response.status_code == 200

            assert detail_result["code"] == 200

            actual_user = detail_result["data"]

        # 6. 验证修改结果
        with allure.step("验证用户昵称"):

            assert actual_user["userId"] == user_id

            assert actual_user["userName"] == username

            assert actual_user["nickName"] == new_nickname

        print("用户修改成功：", username)
        print("原昵称：", user_data["nickName"])
        print("新昵称：", new_nickname)


    @pytest.mark.parametrize(
        "case_name, field, value, expected_msg",
        [
            (
                "修改空用户名",
                "userName",
                "",
                "用户账号不能为空"
            ),
            (
                "修改超长昵称",
                "nickName",
                "n" * 31,
                "用户昵称长度不能超过30个字符"
            ),
            (
                "修改非法邮箱",
                "email",
                "abc123",
                "邮箱格式不正确"
            ),
            (
                "修改超长手机号",
                "phonenumber",
                "1" * 12,
                "手机号码长度不能超过11个字符"
            ),
        ],
        ids=[
            "username_empty",
            "nickname_too_long",
            "email_invalid",
            "phone_too_long",
        ]
    )
    @allure.story("修改用户异常测试")
    @allure.title("修改用户字段校验")
    def test_api_update_user_field_validation(
        self,
        user_api,
        api_user_data,
        case_name,
        field,
        value,
        expected_msg
    ):
        # 1. 获取 Fixture 创建的用户
        user_data = api_user_data

        # 2. 保存原始数据
        original_data = user_data.copy()

        # 3. 构造异常修改请求
        update_data = user_data.copy()
        update_data[field] = value

        # 4. 发送修改请求
        with allure.step(f"执行异常修改场景：{case_name}"):
            response = user_api.update_user(update_data)

            response.raise_for_status()
            result = response.json()

        # 5. 验证业务拒绝结果
        with allure.step("验证后端字段校验"):
            assert result.get("code") != 200, (
                f"{case_name}竟然修改成功：{result}"
            )

            actual_msg = result.get("msg", "")

            assert expected_msg in actual_msg, (
                f"{case_name}提示不符合预期。\n"
                f"预期：{expected_msg}\n"
                f"实际：{actual_msg}"
            )

        # 6. 查询用户详情，验证原有数据没有被破坏
        with allure.step("验证修改失败后原始数据不变"):
            detail_response = user_api.get_user_detail(
                original_data["userId"]
            )

            detail_response.raise_for_status()
            detail_result = detail_response.json()

            assert detail_result.get("code") == 200

            actual_user = detail_result["data"]

            assert actual_user["userName"] == original_data["userName"]
            assert actual_user["nickName"] == original_data["nickName"]
            assert actual_user["email"] == original_data["email"]
            assert actual_user["phonenumber"] == original_data["phonenumber"]

        print(f"{case_name}测试通过：{actual_msg}")
