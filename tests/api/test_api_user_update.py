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
