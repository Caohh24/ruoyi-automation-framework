import pytest
import allure

@pytest.mark.api
@pytest.mark.regression
@allure.feature("用户管理接口")
class TestApiUserCreate:

    @allure.story("新增用户")
    def test_api_add_user(self, api_user_data):

        with allure.step("验证新增用户数据"):
            assert api_user_data["userId"]
            assert api_user_data["userName"]
            assert api_user_data["nickName"]

        print("新增用户成功：", api_user_data["userName"])
        print("用户ID：", api_user_data["userId"])

        with allure.step("验证用户关联信息"):
            assert api_user_data["deptId"] == 103
            assert api_user_data["postIds"] == [2]
            assert api_user_data["roleIds"] == [2]
