
import pytest
import allure

from uuid import uuid4


def _get_role_detail(role_api, role_id):
    """查询角色详情并返回角色数据"""

    response = role_api.get_role_detail(role_id)

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"查询角色详情失败：{result}"
    )

    detail = result.get("data")

    assert isinstance(detail, dict), (
        f"角色详情数据异常：{result}"
    )

    return detail


def _assert_role_update_failed(
    role_api,
    role_data,
    expected_message
):
    """验证角色修改失败"""

    response = role_api.update_role(role_data)

    assert response.status_code == 200, (
        f"HTTP 状态异常：{response.status_code}"
    )

    result = response.json()

    assert result.get("code") == 500, (
        f"预期修改失败，实际响应：{result}"
    )

    assert expected_message in result.get("msg", ""), (
        f"修改失败原因不符合预期：{result}"
    )

    return result


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色修改")
@allure.title("修改角色基本信息并保留原名称和权限字符")
def test_api_role_update_basic_info(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 准备修改数据
    with allure.step("准备角色修改请求数据"):

        role_data = api_role_data.copy()

        role_data["roleSort"] = 88

        role_data["remark"] = "修改后的角色备注"

        # roleName 和 roleKey 保持原值

    # 2. 调用修改接口
    with allure.step("提交角色修改请求"):

        response = role_api.update_role(
            role_data
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"修改角色失败：{result}"
        )

    # 3. 查询修改后的角色详情
    with allure.step("查询修改后的角色详情"):

        detail = _get_role_detail(
            role_api,
            role_id
        )

    # 4. 验证修改结果
    with allure.step("验证角色修改后的字段"):

        assert detail["roleId"] == role_id

        assert detail["roleName"] == (
            api_role_data["roleName"]
        )

        assert detail["roleKey"] == (
            api_role_data["roleKey"]
        )

        assert detail["roleSort"] == 88

        assert detail["remark"] == "修改后的角色备注"

    print("\n角色基本信息修改成功")
    print("角色 ID：", role_id)


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色修改")
@allure.title("修改角色名称和权限字符")
def test_api_role_update_name_and_key(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 生成新的名称和权限字符
    with allure.step("准备新的角色名称和权限字符"):

        new_role_name = (
            f"API修改角色_{uuid4().hex[:8]}"
        )

        new_role_key = (
            f"api_edit_{uuid4().hex[:8]}"
        )

        role_data = api_role_data.copy()

        role_data["roleName"] = new_role_name

        role_data["roleKey"] = new_role_key

    # 2. 提交修改
    with allure.step("提交角色修改请求"):

        response = role_api.update_role(
            role_data
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"修改角色失败：{result}"
        )

    # 3. 查询详情
    with allure.step("查询修改后的角色详情"):

        detail = _get_role_detail(
            role_api,
            role_id
        )

    # 4. 验证新数据
    with allure.step("验证名称和权限字符修改结果"):

        assert detail["roleId"] == role_id

        assert detail["roleName"] == new_role_name

        assert detail["roleKey"] == new_role_key

    print("\n角色名称和权限字符修改成功")
    print("新角色名称：", new_role_name)
    print("新权限字符：", new_role_key)


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    ("duplicate_field", "expected_message"),
    [
        ("roleName", "角色名称已存在"),
        ("roleKey", "角色权限已存在")
    ],
    ids=[
        "duplicate_role_name",
        "duplicate_role_key"
    ]
)
@allure.feature("角色管理接口")
@allure.story("角色修改唯一性校验")
@allure.title("修改角色时{duplicate_field}重复")
def test_api_role_update_duplicate_field(
    role_api,
    create_api_role,
    duplicate_field,
    expected_message
):

    # 1. 创建两个不同的角色
    with allure.step("创建两个测试角色"):

        target_role = create_api_role()

        existing_role = create_api_role()

    # 2. 构造修改数据
    with allure.step("构造重复字段"):

        role_data = target_role.copy()

        if duplicate_field == "roleName":

            # 使用另一个角色的名称
            role_data["roleName"] = (
                existing_role["roleName"]
            )

            # 权限字符保持唯一
            role_data["roleKey"] = (
                f"api_update_{uuid4().hex[:8]}"
            )

        else:

            # 使用另一个角色的权限字符
            role_data["roleKey"] = (
                existing_role["roleKey"]
            )

            # 角色名称保持唯一
            role_data["roleName"] = (
                f"API修改_{uuid4().hex[:8]}"
            )

    # 3. 提交修改请求
    with allure.step(f"验证 {duplicate_field} 重复校验"):

        result = _assert_role_update_failed(
            role_api,
            role_data,
            expected_message
        )

    # 4. 验证修改失败后，原角色没有被错误修改
    with allure.step("验证原角色数据保持不变"):

        detail = _get_role_detail(
            role_api,
            target_role["roleId"]
        )

        assert detail["roleName"] == (
            target_role["roleName"]
        )

        assert detail["roleKey"] == (
            target_role["roleKey"]
        )

    print("\n角色修改唯一性校验成功")
    print("测试字段：", duplicate_field)
    print("错误信息：", result["msg"])


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色状态管理")
@allure.title("角色正常、停用状态切换")
def test_api_role_status_transition(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 验证角色初始状态
    with allure.step("验证角色初始状态为正常"):

        detail = _get_role_detail(
            role_api,
            role_id
        )

        assert detail["status"] == "0"

    # 2. 修改为停用
    with allure.step("将角色修改为停用"):

        response = role_api.change_role_status(
            {
                "roleId": role_id,
                "status": "1"
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"停用角色失败：{result}"
        )

    # 3. 验证停用结果
    with allure.step("查询角色并验证停用状态"):

        detail = _get_role_detail(
            role_api,
            role_id
        )

        assert detail["status"] == "1"

    # 4. 恢复正常
    with allure.step("将角色恢复为正常状态"):

        response = role_api.change_role_status(
            {
                "roleId": role_id,
                "status": "0"
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"恢复角色状态失败：{result}"
        )

    # 5. 验证恢复结果
    with allure.step("查询角色并验证恢复结果"):

        detail = _get_role_detail(
            role_api,
            role_id
        )

        assert detail["status"] == "0"

    print("\n角色状态切换成功")
    print("角色 ID：", role_id)
    print("最终状态：正常")
