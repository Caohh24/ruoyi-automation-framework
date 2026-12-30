
import allure
import pytest


@pytest.mark.api
@pytest.mark.regression
@allure.feature("用户管理接口")
class TestApiUserDetail:

    @allure.story("查询用户详情")
    @allure.title("验证用户基本信息")
    def test_api_get_user_detail(
        self,
        user_api,
        api_user_data
    ):
        # 1. 获取测试用户 ID
        user_id = api_user_data["userId"]

        # 2. 查询用户详情
        with allure.step("调用用户详情接口"):
            response = user_api.get_user_detail(user_id)

            response.raise_for_status()
            result = response.json()

        # 3. 验证业务响应
        assert result.get("code") == 200

        # 4. 获取用户基本信息
        actual_user = result.get("data")

        assert isinstance(actual_user, dict)

        # 5. 验证用户字段
        with allure.step("验证用户基本信息"):
            assert actual_user["userId"] == user_id

            assert (
                actual_user["userName"]
                == api_user_data["userName"]
            )

            assert (
                actual_user["nickName"]
                == api_user_data["nickName"]
            )

            assert (
                actual_user["deptId"]
                == api_user_data["deptId"]
            )

    @allure.story("查询用户关联信息")
    @allure.title("验证用户岗位和角色关联")
    def test_api_get_user_relation(
        self,
        user_api,
        api_user_data
    ):
        # 1. 查询用户详情
        response = user_api.get_user_detail(
            api_user_data["userId"]
        )

        response.raise_for_status()
        result = response.json()

        assert result.get("code") == 200

        # 2. 验证岗位关联
        with allure.step("验证用户岗位关联"):
            actual_post_ids = result.get("postIds")

            assert isinstance(actual_post_ids, list)

            assert actual_post_ids == (
                api_user_data["postIds"]
            )

        # 3. 验证角色关联
        with allure.step("验证用户角色关联"):
            actual_role_ids = result.get("roleIds")

            assert isinstance(actual_role_ids, list)

            assert actual_role_ids == (
                api_user_data["roleIds"]
            )

        # 4. 验证角色和岗位选项数据
        assert isinstance(result.get("roles"), list)
        assert isinstance(result.get("posts"), list)

        print("用户详情及关联信息验证通过")
