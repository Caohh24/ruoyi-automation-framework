import pytest
import allure
from uuid import uuid4

from pages.user_page import UserPage

@pytest.mark.api
@pytest.mark.regression
@allure.epic("若依后台管理系统")
@allure.feature("API + UI 混合自动化")
class TestApiUiUserUpdate:

    @allure.story("API修改用户，UI验证")
    @allure.title("验证API修改的用户昵称在UI页面正确显示")

    def test_api_update_user_ui_verify(
        self,
        user_api,
        api_user_data,
        logged_in_driver
    ):

        # 1. 获取API Fixture创建的用户
        user_data = api_user_data

        user_id = user_data["userId"]
        username = user_data["userName"]
        old_nickname = user_data["nickName"]

        # 2. 生成新的昵称
        new_nickname = f"混合测试_{uuid4().hex[:6]}"

        # 3. 复制用户数据并修改昵称
        update_data = user_data.copy()
        update_data["nickName"] = new_nickname

        with allure.step("通过API修改用户昵称"):

            response = user_api.update_user(update_data)

            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200, (
                f"API修改用户失败：{result}"
            )

        with allure.step("通过API确认修改结果"):

            response = user_api.get_user_detail(user_id)

            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200

            actual_nickname = result["data"]["nickName"]

            assert actual_nickname == new_nickname

        # 4. 初始化UI页面对象
        user_page = UserPage(logged_in_driver)

        with allure.step("进入若依用户管理页面"):

            user_page.open_user_management()

            assert user_page.is_user_management_page()

        # 5. 搜索API修改的用户
        with allure.step("通过UI搜索测试用户"):

            user_page.search_by_username(username)

            usernames = user_page.wait_for_usernames()

            assert username in usernames

        # 6. 获取页面实际显示的昵称
        with allure.step("验证UI显示修改后的昵称"):

            actual_ui_nickname = (
                user_page.get_user_nickname(username)
            )

            assert actual_ui_nickname == new_nickname, (
                f"用户昵称不一致，"
                f"原昵称：{old_nickname}，"
                f"预期：{new_nickname}，"
                f"实际：{actual_ui_nickname}"
            )

        print(f"\n测试用户名：{username}")
        print(f"用户ID：{user_id}")
        print(f"原昵称：{old_nickname}")
        print(f"修改后昵称：{new_nickname}")
        print(f"UI实际昵称：{actual_ui_nickname}")
