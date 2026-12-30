
import pytest
import allure


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("接口框架验证")
@allure.title("角色创建、详情查询及选择列表验证")
def test_api_role_framework(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 查询角色详情
    with allure.step("查询新增角色详情"):

        response = role_api.get_role_detail(
            role_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        detail = result.get("data")

        assert detail is not None

        assert detail["roleId"] == role_id

        assert (
            detail["roleName"]
            == api_role_data["roleName"]
        )

        assert (
            detail["roleKey"]
            == api_role_data["roleKey"]
        )

    # 2. 查询角色选择列表
    with allure.step("查询角色选择列表"):

        response = role_api.get_role_option_list()

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        roles = result.get("data")

        assert isinstance(roles, list)

    # 3. 确认新建角色出现在选择列表
    with allure.step("验证角色选择列表数据"):

        matched_roles = [
            role for role in roles
            if role.get("roleId") == role_id
        ]

        assert len(matched_roles) == 1

        assert (
            matched_roles[0]["roleName"]
            == api_role_data["roleName"]
        )

    print("\n角色 API 框架验证成功")
    print("角色名称：", api_role_data["roleName"])
    print("角色 ID：", role_id)
