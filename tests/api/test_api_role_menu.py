
import pytest
import allure


def _get_role_menu_state(role_api, role_id):
    """获取角色菜单树及当前已选菜单 ID"""

    response = role_api.get_role_menu_tree(
        role_id
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"获取角色菜单权限失败：{result}"
    )

    menus = result.get("menus")
    checked_keys = result.get("checkedKeys")

    assert isinstance(menus, list), (
        f"菜单树数据格式异常：{result}"
    )

    assert isinstance(checked_keys, list), (
        f"checkedKeys 数据格式异常：{result}"
    )

    checked_menu_ids = {
        int(menu_id)
        for menu_id in checked_keys
    }

    return menus, checked_menu_ids


def _find_menu_id_by_label(menus, target_label):
    """根据菜单名称递归获取菜单 ID"""

    for menu in menus:

        if menu.get("label") == target_label:
            return int(menu["id"])

        children = menu.get("children") or []

        found_id = _find_menu_id_by_label(
            children,
            target_label
        )

        if found_id is not None:
            return found_id

    return None


def _get_test_menu_ids(menus):
    """获取本节需要使用的两个真实菜单 ID"""

    user_menu_id = _find_menu_id_by_label(
        menus,
        "用户管理"
    )

    role_menu_id = _find_menu_id_by_label(
        menus,
        "角色管理"
    )

    assert user_menu_id is not None, (
        "菜单树中没有找到用户管理菜单"
    )

    assert role_menu_id is not None, (
        "菜单树中没有找到角色管理菜单"
    )

    assert user_menu_id != role_menu_id, (
        "用户管理和角色管理菜单 ID 不应相同"
    )

    return {
        "用户管理": user_menu_id,
        "角色管理": role_menu_id
    }


def _update_role_menu_ids(
    role_api,
    role_data,
    menu_ids
):
    """修改角色菜单权限"""

    payload = role_data.copy()

    payload["menuIds"] = list(menu_ids)

    response = role_api.update_role(
        payload
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"角色菜单权限修改失败：{result}"
    )

    return result


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色菜单权限分配")
@allure.title("给角色分配多个菜单权限")
def test_api_role_assign_multiple_menus(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 查询角色初始菜单权限
    with allure.step("查询角色初始菜单权限"):

        menus, initial_menu_ids = (
            _get_role_menu_state(
                role_api,
                role_id
            )
        )

        assert initial_menu_ids == set(), (
            f"新建角色初始菜单权限不为空："
            f"{initial_menu_ids}"
        )

    # 2. 获取真实菜单 ID
    with allure.step("获取用户管理和角色管理菜单 ID"):

        menu_mapping = _get_test_menu_ids(
            menus
        )

        expected_menu_ids = set(
            menu_mapping.values()
        )

    # 3. 分配菜单权限
    with allure.step("提交角色菜单权限分配请求"):

        result = _update_role_menu_ids(
            role_api,
            api_role_data,
            expected_menu_ids
        )

    # 4. 重新查询角色菜单权限
    with allure.step("查询分配后的菜单权限"):

        _, actual_menu_ids = (
            _get_role_menu_state(
                role_api,
                role_id
            )
        )

    # 5. 验证关联结果
    with allure.step("验证菜单权限分配结果"):

        assert actual_menu_ids == expected_menu_ids, (
            f"菜单权限分配不正确，"
            f"预期：{expected_menu_ids}，"
            f"实际：{actual_menu_ids}"
        )

    print("\n角色菜单权限分配成功")
    print("角色 ID：", role_id)
    print("菜单映射：", menu_mapping)
    print("后端响应：", result)


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色菜单权限修改")
@allure.title("修改角色菜单权限并移除指定菜单")
def test_api_role_update_menu_permissions(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 获取菜单 ID
    with allure.step("获取需要操作的菜单 ID"):

        menus, _ = _get_role_menu_state(
            role_api,
            role_id
        )

        menu_mapping = _get_test_menu_ids(
            menus
        )

        user_menu_id = menu_mapping["用户管理"]

        role_menu_id = menu_mapping["角色管理"]

    # 2. 首先给角色分配两个菜单
    with allure.step("给角色分配两个菜单权限"):

        initial_menu_ids = [
            user_menu_id,
            role_menu_id
        ]

        _update_role_menu_ids(
            role_api,
            api_role_data,
            initial_menu_ids
        )

    # 3. 验证两个菜单都已关联
    with allure.step("确认初始关联关系"):

        _, initial_checked_ids = (
            _get_role_menu_state(
                role_api,
                role_id
            )
        )

        assert initial_checked_ids == set(
            initial_menu_ids
        )

    # 4. 修改菜单权限，只保留用户管理
    with allure.step("移除角色管理菜单权限"):

        new_menu_ids = [
            user_menu_id
        ]

        _update_role_menu_ids(
            role_api,
            api_role_data,
            new_menu_ids
        )

    # 5. 查询修改后的关联关系
    with allure.step("查询修改后的菜单权限"):

        _, actual_menu_ids = (
            _get_role_menu_state(
                role_api,
                role_id
            )
        )

    # 6. 验证菜单权限
    with allure.step("验证保留和移除结果"):

        assert actual_menu_ids == {
            user_menu_id
        }, (
            f"角色菜单权限修改不正确，"
            f"预期：{{{user_menu_id}}}，"
            f"实际：{actual_menu_ids}"
        )

        assert role_menu_id not in actual_menu_ids

        assert user_menu_id in actual_menu_ids

    print("\n角色菜单权限修改成功")
    print("保留菜单：用户管理")
    print("移除菜单：角色管理")
    print("最终菜单 ID：", actual_menu_ids)


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色菜单权限清理")
@allure.title("清空角色全部菜单权限")
def test_api_role_clear_all_menu_permissions(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 获取菜单 ID
    with allure.step("获取测试菜单 ID"):

        menus, _ = _get_role_menu_state(
            role_api,
            role_id
        )

        menu_mapping = _get_test_menu_ids(
            menus
        )

        initial_menu_ids = list(
            menu_mapping.values()
        )

    # 2. 先给角色分配两个菜单
    with allure.step("准备已有菜单关联"):

        _update_role_menu_ids(
            role_api,
            api_role_data,
            initial_menu_ids
        )

    # 3. 验证初始关联
    with allure.step("确认角色已经拥有两个菜单"):

        _, actual_menu_ids = (
            _get_role_menu_state(
                role_api,
                role_id
            )
        )

        assert actual_menu_ids == set(
            initial_menu_ids
        )

    # 4. 提交空菜单列表
    with allure.step("清空角色菜单权限"):

        result = _update_role_menu_ids(
            role_api,
            api_role_data,
            []
        )

    # 5. 重新查询关联结果
    with allure.step("查询清空后的菜单权限"):

        _, remaining_menu_ids = (
            _get_role_menu_state(
                role_api,
                role_id
            )
        )

    # 6. 验证全部清空
    with allure.step("确认角色不再关联任何菜单"):

        assert remaining_menu_ids == set(), (
            f"角色菜单权限未完全清空："
            f"{remaining_menu_ids}"
        )

    print("\n角色全部菜单权限清理成功")
    print("角色 ID：", role_id)
    print("后端响应：", result)
