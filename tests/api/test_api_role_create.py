
import pytest
import allure

from uuid import uuid4


def _build_role_payload(role_data):
    """复制角色数据，移除数据库生成的字段"""

    payload = role_data.copy()

    for field in [
        "roleId",
        "createTime",
        "updateTime",
        "createBy",
        "updateBy"
    ]:
        payload.pop(field, None)

    return payload


def _assert_role_add_failed(
    role_api,
    payload,
    expected_message
):
    """验证角色新增失败"""

    response = role_api.add_role(payload)

    assert response.status_code == 200, (
        f"HTTP状态异常：{response.status_code}"
    )

    result = response.json()

    assert result.get("code") == 500, (
        f"预期新增失败，实际响应：{result}"
    )

    assert expected_message in result.get("msg", ""), (
        f"失败原因不符合预期：{result}"
    )

    return result


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色新增")
@allure.title("正常新增角色")
def test_api_role_create_success(
    api_role_data
):

    with allure.step("验证角色新增成功"):

        role_id = api_role_data.get("roleId")

        assert role_id is not None

        assert api_role_data.get("roleName")

        assert api_role_data.get("roleKey")

    print("\n角色新增成功")
    print("角色ID：", role_id)
    print("角色名称：", api_role_data["roleName"])


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色新增")
@allure.title("新增角色后验证数据持久化")
def test_api_role_create_persistence(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    with allure.step("查询新增角色详情"):

        response = role_api.get_role_detail(
            role_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        actual_role = result.get("data")

        assert isinstance(actual_role, dict)

    with allure.step("验证新增角色字段"):

        expected_fields = [
            "roleId",
            "roleName",
            "roleKey",
            "roleSort",
            "dataScope",
            "status",
            "remark",
            "menuCheckStrictly",
            "deptCheckStrictly"
        ]

        for field in expected_fields:

            assert actual_role.get(field) == (
                api_role_data[field]
            ), (
                f"角色字段 {field} 保存错误，"
                f"预期：{api_role_data[field]}，"
                f"实际：{actual_role.get(field)}"
            )

    print("\n角色新增持久化验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色唯一性校验")
@allure.title("新增角色时重复角色名称")
def test_api_role_create_duplicate_name(
    role_api,
    api_role_data
):

    with allure.step("准备重复角色名称数据"):

        role_data = _build_role_payload(
            api_role_data
        )

        # 保留原角色名称
        # 修改权限字符，保证权限字符不重复
        role_data["roleKey"] = (
            f"api_dup_{uuid4().hex[:8]}"
        )

    with allure.step("提交重复角色名称请求"):

        result = _assert_role_add_failed(
            role_api,
            role_data,
            "角色名称已存在"
        )

    print("\n重复角色名称校验成功")
    print("响应信息：", result["msg"])


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色唯一性校验")
@allure.title("新增角色时重复权限字符")
def test_api_role_create_duplicate_key(
    role_api,
    api_role_data
):

    with allure.step("准备重复权限字符数据"):

        role_data = _build_role_payload(
            api_role_data
        )

        # 生成新的角色名称
        role_data["roleName"] = (
            f"API新增_{uuid4().hex[:8]}"
        )

        # 保留原有权限字符
        # 使 roleKey 重复

    with allure.step("提交重复权限字符请求"):

        result = _assert_role_add_failed(
            role_api,
            role_data,
            "角色权限已存在"
        )

    print("\n重复权限字符校验成功")
    print("响应信息：", result["msg"])


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色唯一性校验")
@allure.title("角色名称和权限字符同时重复")
def test_api_role_create_duplicate_both(
    role_api,
    api_role_data
):

    with allure.step("准备两个重复字段"):

        role_data = _build_role_payload(
            api_role_data
        )

        # roleName 和 roleKey 都保持原值

    with allure.step("提交新增请求"):

        result = _assert_role_add_failed(
            role_api,
            role_data,
            "角色名称已存在"
        )

    print("\n两个字段同时重复校验成功")
    print("后端优先返回：", result["msg"])


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色参数校验")
@allure.title("新增角色时角色名称为空")
def test_api_role_create_empty_name(
    role_api,
    api_role_data
):

    with allure.step("准备缺少角色名称的数据"):

        role_data = _build_role_payload(
            api_role_data
        )

        role_data["roleName"] = ""

        # 使用新的权限字符，排除重复校验干扰
        role_data["roleKey"] = (
            f"api_empty_{uuid4().hex[:8]}"
        )

    with allure.step("提交角色名称为空的请求"):

        response = role_api.add_role(
            role_data
        )

        assert response.status_code == 200

        result = response.json()

    with allure.step("验证后端参数校验结果"):

        assert result.get("code") == 500, (
            f"预期角色名称校验失败：{result}"
        )

        assert "角色名称" in result.get("msg", "")

    print("\n角色名称必填校验成功")
    print("响应信息：", result["msg"])



@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色菜单关联")
@allure.title("新增角色后验证菜单关联")
def test_api_role_create_menu_relation(
    role_api,
    api_role_with_menu_data
):

    role_id = api_role_with_menu_data["roleId"]

    # 1. 获取预期关联的菜单 ID
    with allure.step("获取角色创建时提交的菜单 ID"):

        expected_menu_ids = {
            int(menu_id)
            for menu_id in api_role_with_menu_data["menuIds"]
        }

        assert expected_menu_ids, (
            "测试角色没有配置菜单 ID"
        )

    # 2. 查询角色菜单关联信息
    with allure.step("查询角色菜单关联信息"):

        response = role_api.get_role_menu_tree(role_id)

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"查询角色菜单失败：{result}"
        )

    # 3. 验证实际关联结果
    with allure.step("验证角色菜单关联结果"):

        checked_keys = result.get("checkedKeys")

        assert isinstance(checked_keys, list), (
            f"checkedKeys 格式异常：{result}"
        )

        actual_menu_ids = {
            int(menu_id)
            for menu_id in checked_keys
        }

        assert actual_menu_ids == expected_menu_ids, (
            f"角色菜单关联不正确，"
            f"预期：{expected_menu_ids}，"
            f"实际：{actual_menu_ids}"
        )

    print("\n角色菜单关联验证成功")
    print("角色 ID：", role_id)
    print("菜单 ID：", actual_menu_ids)

