import pytest
import allure

from pages.user_page import UserPage

@pytest.mark.api
@pytest.mark.regression
@allure.epic("若依后台管理系统")
@allure.feature("API + UI 混合自动化")
class TestApiUiUser:

    @allure.story("API 创建用户，UI 验证用户")
    @allure.title("验证 API 创建的用户能够在 UI 页面查询")
    def test_api_create_user_ui_verify(
        self,
        api_user_data,
        logged_in_driver
    ):
        """API 创建用户，Selenium 验证用户"""

        # 1. 获取 API 创建的用户数据
        user_name = api_user_data["userName"]

        with allure.step("验证 API 已成功创建测试用户"):

            assert api_user_data["userId"], (
                "API 创建用户后未获取到 userId"
            )

            assert user_name, "测试用户名为空"

        # 2. 创建 UserPage 页面对象
        user_page = UserPage(logged_in_driver)

        with allure.step("进入若依用户管理页面"):

            user_page.open_user_management()

            assert user_page.is_user_management_page(), (
                "未能正常进入用户管理页面"
            )

        # 3. 搜索 API 创建的用户
        with allure.step("通过 UI 搜索 API 创建的用户"):

            user_page.search_by_username(user_name)

            usernames = user_page.wait_for_usernames()

        # 4. 验证页面展示结果
        with allure.step("验证用户是否正确显示"):

            assert user_name in usernames, (
                f"UI 页面未查询到 API 创建的用户：{user_name}，"
                f"实际结果：{usernames}"
            )

        print(f"\n混合自动化验证成功：{user_name}")
        print(f"用户ID：{api_user_data['userId']}")
