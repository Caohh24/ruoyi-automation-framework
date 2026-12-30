import json
import pytest
import allure


def _get_role_data_scope(role_api, role_id):
    """查询角色当前的数据权限"""

    response = role_api.get_role_detail(
        role_id
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"查询角色详情失败：{result}"
    )

    role_detail = result.get("data")

    assert isinstance(role_detail, dict), (
        f"角色详情数据异常：{result}"
    )

    return str(role_detail.get("dataScope"))


def _get_role_dept_state(role_api, role_id):
    """获取角色部门树及已选部门 ID"""

    response = role_api.get_role_dept_tree(
        role_id
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"查询角色部门树失败：{result}"
    )

    depts = result.get("depts")
    checked_keys = result.get("checkedKeys")

    assert isinstance(depts, list), (
        f"部门树数据异常：{result}"
    )

    assert isinstance(checked_keys, list), (
        f"部门选中数据异常：{result}"
    )

    actual_dept_ids = {
        int(dept_id)
        for dept_id in checked_keys
    }

    return depts, actual_dept_ids



def _find_dept_id_by_name(depts, target_name):
    """根据部门名称递归查找部门 ID"""

    for dept in depts:

        # 若依部门树实际使用 label 和 id
        if dept.get("label") == target_name:
            return int(dept["id"])

        # 递归查找下级部门
        children = dept.get("children") or []

        found_id = _find_dept_id_by_name(
            children,
            target_name
        )

        if found_id is not None:
            return found_id

    return None



def _update_role_data_scope(
    role_api,
    role_id,
    data_scope,
    dept_ids=None
):
    """修改角色数据权限"""

    payload = {
        "roleId": role_id,
        "dataScope": str(data_scope),
        "deptIds": (
            dept_ids
            if dept_ids is not None
            else []
        ),
        "deptCheckStrictly": True
    }

    response = role_api.update_role_data_scope(
        payload
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"修改角色数据权限失败：{result}"
    )

    return result


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色数据权限配置")
@pytest.mark.parametrize(
    "data_scope",
    [
        pytest.param("1", id="全部数据权限"),
        pytest.param("2", id="自定义数据权限"),
        pytest.param("3", id="本部门数据权限"),
        pytest.param("4", id="本部门及以下数据权限"),
        pytest.param("5", id="仅本人数据权限")
    ]
)
def test_api_role_data_scope_options(
    role_api,
    api_role_data,
    data_scope
):

    role_id = api_role_data["roleId"]

    # 1. 准备部门权限数据
    with allure.step("准备数据权限配置"):

        dept_ids = []

        if data_scope == "2":

            depts, _ = _get_role_dept_state(
                role_api,
                role_id
            )

            dept_id = _find_dept_id_by_name(
                depts,
                "研发部门"
            )

            assert dept_id is not None, (
                "部门树中没有找到研发部门"
            )

            dept_ids = [dept_id]

    # 2. 提交数据权限修改请求
    with allure.step("提交角色数据权限配置"):

        result = _update_role_data_scope(
            role_api,
            role_id,
            data_scope,
            dept_ids
        )

    # 3. 查询角色详情
    with allure.step("查询修改后的角色详情"):

        actual_scope = _get_role_data_scope(
            role_api,
            role_id
        )

    # 4. 验证数据权限类型
    with allure.step("验证数据权限配置"):

        assert actual_scope == data_scope, (
            f"数据权限配置错误，"
            f"预期：{data_scope}，"
            f"实际：{actual_scope}"
        )

    # 5. 查询部门关联结果
    with allure.step("验证部门关联关系"):

        _, actual_dept_ids = (
            _get_role_dept_state(
                role_api,
                role_id
            )
        )

        assert actual_dept_ids == set(dept_ids), (
            f"部门关联错误，"
            f"预期：{set(dept_ids)}，"
            f"实际：{actual_dept_ids}"
        )

    print("\n角色数据权限配置成功")
    print("角色 ID：", role_id)
    print("数据权限类型：", data_scope)
    print("关联部门 ID：", actual_dept_ids)


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色数据权限修改")
@allure.title("修改数据权限并清理原有部门关联")
def test_api_role_update_data_scope(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 获取真实部门 ID
    with allure.step("获取研发部门 ID"):

        depts, _ = _get_role_dept_state(
            role_api,
            role_id
        )

        dept_id = _find_dept_id_by_name(
            depts,
            "研发部门"
        )

        assert dept_id is not None

    # 2. 设置自定义数据权限
    with allure.step("配置自定义数据权限"):

        _update_role_data_scope(
            role_api,
            role_id,
            "2",
            [dept_id]
        )

    # 3. 验证原始部门关联
    with allure.step("验证研发部门关联成功"):

        _, initial_dept_ids = (
            _get_role_dept_state(
                role_api,
                role_id
            )
        )

        assert initial_dept_ids == {
            dept_id
        }

    # 4. 修改为本部门数据权限
    with allure.step("修改为本部门数据权限"):

        _update_role_data_scope(
            role_api,
            role_id,
            "3",
            []
        )

    # 5. 查询修改后的数据权限
    with allure.step("查询修改后的角色数据权限"):

        actual_scope = _get_role_data_scope(
            role_api,
            role_id
        )

        _, remaining_dept_ids = (
            _get_role_dept_state(
                role_api,
                role_id
            )
        )

    # 6. 验证修改结果
    with allure.step("验证数据权限修改结果"):

        assert actual_scope == "3", (
            f"数据权限修改失败：{actual_scope}"
        )

        assert remaining_dept_ids == set(), (
            f"原有部门关联未清理："
            f"{remaining_dept_ids}"
        )

    print("\n角色数据权限修改成功")
    print("最终数据权限：", actual_scope)
    print("剩余部门关联：", remaining_dept_ids)
