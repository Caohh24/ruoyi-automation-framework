
import pytest
import allure

from factories.api_dept_factory import ApiDeptFactory
from factories.api_user_factory import ApiUserFactory

@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门基础功能")
@allure.title("新增部门并验证详情和列表数据")
def test_api_dept_create_detail_and_list(
    dept_api,
    api_dept_data
):

    dept_id = api_dept_data["deptId"]

    dept_name = api_dept_data["deptName"]

    parent_id = api_dept_data["parentId"]

    print("\n========== 部门 API 测试 ==========")

    print("部门 ID：", dept_id)
    print("部门名称：", dept_name)
    print("上级部门 ID：", parent_id)

    # 1. 查询部门详情
    with allure.step("查询新增部门详情"):

        response = dept_api.get_dept_detail(
            dept_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        actual_dept = result.get("data")

        assert isinstance(actual_dept, dict)

    # 2. 验证部门基本字段
    with allure.step("验证部门详情字段"):

        assert actual_dept["deptId"] == dept_id

        assert actual_dept["deptName"] == dept_name

        assert str(actual_dept["parentId"]) == str(parent_id)

        assert str(actual_dept["status"]) == "0"

        # ancestors 应由后端自动生成
        assert actual_dept.get("ancestors")

        assert str(parent_id) in (
            actual_dept["ancestors"].split(",")
        )

    # 3. 查询部门列表
    with allure.step("根据部门名称查询部门列表"):

        response = dept_api.get_dept_list(
            params={
                "deptName": dept_name
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        dept_list = result.get("data")

        assert isinstance(dept_list, list)

    # 4. 验证部门在列表中唯一存在
    with allure.step("验证部门列表数据"):

        matched_depts = [
            dept for dept in dept_list
            if dept.get("deptId") == dept_id
        ]

        assert len(matched_depts) == 1

        assert (
            matched_depts[0]["deptName"]
            == dept_name
        )

    print("\n部门创建、详情及列表验证成功")
    print("==================================")



@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门查询")
@allure.title("根据部门名称和上级部门查询")
def test_api_dept_list_filter(
    dept_api,
    api_dept_data
):

    dept_id = api_dept_data["deptId"]
    dept_name = api_dept_data["deptName"]
    parent_id = api_dept_data["parentId"]

    with allure.step("根据部门名称和上级部门查询"):

        response = dept_api.get_dept_list(
            params={
                "deptName": dept_name,
                "parentId": parent_id
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        dept_list = result.get("data")

        assert isinstance(dept_list, list)

    with allure.step("验证查询结果"):

        matched_depts = [
            dept for dept in dept_list
            if str(dept.get("deptId")) == str(dept_id)
        ]

        assert len(matched_depts) == 1, (
            f"没有找到目标部门：{dept_name}"
        )

        for dept in dept_list:

            assert str(dept.get("parentId")) == str(parent_id)

            assert dept_name in dept.get("deptName", "")

    print("\n部门多条件查询验证成功")


def _get_dept_detail(dept_api, dept_id):
    """查询部门详情并返回部门数据"""

    response = dept_api.get_dept_detail(
        dept_id
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"查询部门详情失败：{result}"
    )

    dept = result.get("data")

    assert isinstance(dept, dict), (
        f"部门详情数据异常：{result}"
    )

    return dept


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门树形结构")
@allure.title("三级部门层级关系及排除子孙部门验证")
def test_api_dept_hierarchy_and_exclude(
    dept_api,
    create_api_dept
):

    # 1. 创建三级部门
    with allure.step("创建三级部门结构"):

        dept_a = create_api_dept(
            parent_id=103
        )

        dept_b = create_api_dept(
            parent_id=dept_a["deptId"]
        )

        dept_c = create_api_dept(
            parent_id=dept_b["deptId"]
        )

    dept_a_id = dept_a["deptId"]
    dept_b_id = dept_b["deptId"]
    dept_c_id = dept_c["deptId"]

    print("\n========== 三级部门层级测试 ==========")
    print("一级部门：", dept_a_id)
    print("二级部门：", dept_b_id)
    print("三级部门：", dept_c_id)

    # 2. 查询实际部门详情
    with allure.step("查询三个部门的详情"):

        parent_dept = _get_dept_detail(
            dept_api,
            103
        )

        actual_a = _get_dept_detail(
            dept_api,
            dept_a_id
        )

        actual_b = _get_dept_detail(
            dept_api,
            dept_b_id
        )

        actual_c = _get_dept_detail(
            dept_api,
            dept_c_id
        )

    # 3. 验证一级部门关系
    with allure.step("验证一级部门层级关系"):

        expected_a_ancestors = (
            f"{parent_dept['ancestors']},103"
        )

        assert str(actual_a["parentId"]) == "103"

        assert (
            actual_a["ancestors"]
            == expected_a_ancestors
        )

    # 4. 验证二级部门关系
    with allure.step("验证二级部门层级关系"):

        expected_b_ancestors = (
            f"{actual_a['ancestors']},{dept_a_id}"
        )

        assert str(actual_b["parentId"]) == str(dept_a_id)

        assert (
            actual_b["ancestors"]
            == expected_b_ancestors
        )

    # 5. 验证三级部门关系
    with allure.step("验证三级部门层级关系"):

        expected_c_ancestors = (
            f"{actual_b['ancestors']},{dept_b_id}"
        )

        assert str(actual_c["parentId"]) == str(dept_b_id)

        assert (
            actual_c["ancestors"]
            == expected_c_ancestors
        )

        ancestors_c = actual_c["ancestors"].split(",")

        assert str(dept_a_id) in ancestors_c

        assert str(dept_b_id) in ancestors_c

    # 6. 查询排除一级部门及其子孙部门后的列表
    with allure.step("查询排除一级部门及其子孙部门的列表"):

        response = dept_api.get_dept_exclude_list(
            dept_a_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        remaining_depts = result.get("data")

        assert isinstance(remaining_depts, list)

    # 7. 验证三个测试部门都已经被排除
    with allure.step("验证部门自身及所有子孙部门均被排除"):

        remaining_ids = {
            str(dept.get("deptId"))
            for dept in remaining_depts
        }

        assert str(dept_a_id) not in remaining_ids

        assert str(dept_b_id) not in remaining_ids

        assert str(dept_c_id) not in remaining_ids

        # 8. 验证上级部门仍然存在
        assert "103" in remaining_ids, (
            "排除部门时不应该同时排除它的上级部门"
        )

    print("\n三级部门层级关系验证成功")
    print("部门排除接口验证成功")
    print("======================================")


def _assert_dept_create_rejected(
    response,
    expected_message
):
    """验证部门新增请求被后端拒绝"""

    response.raise_for_status()

    result = response.json()

    assert result.get("code") != 200, (
        f"新增部门本应失败，但接口返回成功：{result}"
    )

    assert expected_message in result.get("msg", ""), (
        f"错误提示不符合预期：{result}"
    )

    print(
        f"新增部门按预期被拒绝：{result.get('msg')}"
    )

    return result


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门新增参数校验")
@allure.title("同一父部门下禁止创建同名部门")
def test_api_dept_create_duplicate_name_same_parent(
    dept_api,
    api_dept_data
):

    dept_name = api_dept_data["deptName"]

    parent_id = api_dept_data["parentId"]

    # 1. 使用已经存在的部门名称构造新增数据
    duplicate_data = ApiDeptFactory.build(
        parent_id=parent_id,
        dept_name=dept_name
    )

    # 2. 再次调用新增接口
    with allure.step("重复创建同级部门"):

        response = dept_api.add_dept(
            duplicate_data
        )

        _assert_dept_create_rejected(
            response,
            "部门名称已存在"
        )

    # 3. 查询同级部门
    with allure.step("验证没有产生重复部门"):

        response = dept_api.get_dept_list(
            params={
                "deptName": dept_name,
                "parentId": parent_id
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        rows = result.get("data")

        matched_depts = [
            dept for dept in rows
            if (
                dept.get("deptName") == dept_name
                and str(dept.get("parentId")) == str(parent_id)
            )
        ]

        assert len(matched_depts) == 1

        assert (
            str(matched_depts[0]["deptId"])
            == str(api_dept_data["deptId"])
        )

    print("\n同级部门名称唯一性验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门新增参数校验")
@allure.title("不同父部门允许创建相同名称的部门")
def test_api_dept_create_same_name_different_parent(
    dept_api,
    create_api_dept
):

    # 1. 创建两个不同的父部门
    parent_a = create_api_dept(
        parent_id=103
    )

    parent_b = create_api_dept(
        parent_id=103
    )

    # 2. 使用部门 A 的名称，在部门 B 下创建子部门
    child_b = create_api_dept(
        parent_id=parent_b["deptId"],
        dept_name=parent_a["deptName"]
    )

    # 3. 验证两个部门名称相同
    assert (
        parent_a["deptName"]
        == child_b["deptName"]
    )

    # 4. 验证部门 ID 不同
    assert (
        parent_a["deptId"]
        != child_b["deptId"]
    )

    # 5. 验证直接上级不同
    assert (
        str(parent_a["parentId"])
        != str(child_b["parentId"])
    )

    # 6. 重新查询两个部门详情
    actual_a = _get_dept_detail(
        dept_api,
        parent_a["deptId"]
    )

    actual_b = _get_dept_detail(
        dept_api,
        child_b["deptId"]
    )

    assert actual_a["deptName"] == actual_b["deptName"]

    assert (
        str(actual_a["parentId"])
        != str(actual_b["parentId"])
    )

    print("\n不同父部门允许同名验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门新增参数校验")
@allure.title("部门名称为空时禁止新增")
def test_api_dept_create_blank_name_rejected(
    dept_api
):

    # 1. 生成合法的其他字段
    dept_data = ApiDeptFactory.build()

    # 2. 将部门名称设置为空
    dept_data["deptName"] = ""

    # 3. 调用新增接口
    with allure.step("提交空部门名称"):

        response = dept_api.add_dept(
            dept_data
        )

        _assert_dept_create_rejected(
            response,
            "部门名称不能为空"
        )

    print("\n部门名称必填校验成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门新增参数校验")
@allure.title("显示顺序为空时禁止新增部门")
def test_api_dept_create_missing_order_num_rejected(
    dept_api
):

    # 1. 生成完整部门数据
    dept_data = ApiDeptFactory.build()

    # 2. 删除显示顺序字段
    dept_data.pop("orderNum")

    # 3. 调用新增接口
    with allure.step("提交缺少显示顺序的部门数据"):

        response = dept_api.add_dept(
            dept_data
        )

        _assert_dept_create_rejected(
            response,
            "显示顺序不能为空"
        )

    print("\n部门显示顺序必填校验成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门新增业务限制")
@allure.title("禁止在停用部门下新增子部门")
def test_api_dept_create_under_disabled_parent_rejected(
    dept_api,
    create_api_dept
):

    # 1. 创建一个停用状态的父部门
    disabled_parent = create_api_dept(
        parent_id=103,
        status="1"
    )

    disabled_parent_id = disabled_parent["deptId"]

    # 2. 验证父部门确实处于停用状态
    actual_parent = _get_dept_detail(
        dept_api,
        disabled_parent_id
    )

    assert str(actual_parent["status"]) == "1"

    # 3. 构造子部门数据
    child_data = ApiDeptFactory.build(
        parent_id=disabled_parent_id
    )

    # 4. 尝试在停用部门下面新增子部门
    with allure.step("尝试在停用部门下新增子部门"):

        response = dept_api.add_dept(
            child_data
        )

        _assert_dept_create_rejected(
            response,
            "部门停用，不允许新增"
        )

    # 5. 验证子部门没有创建成功
    with allure.step("验证没有产生子部门"):

        response = dept_api.get_dept_list(
            params={
                "deptName": child_data["deptName"],
                "parentId": disabled_parent_id
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        matched_depts = [
            dept for dept in result.get("data", [])
            if (
                dept.get("deptName") == child_data["deptName"]
                and str(dept.get("parentId")) == str(disabled_parent_id)
            )
        ]

        assert not matched_depts

    print("\n停用父部门新增限制验证成功")


def _build_dept_update_data(
    dept_detail,
    **overrides
):
    """根据部门详情构造完整修改请求数据"""

    update_data = {
        "deptId": dept_detail["deptId"],
        "parentId": dept_detail["parentId"],
        "deptName": dept_detail["deptName"],
        "orderNum": dept_detail["orderNum"],
        "leader": dept_detail.get("leader") or "",
        "phone": dept_detail.get("phone") or "",
        "email": dept_detail.get("email") or "",
        "status": dept_detail.get("status") or "0"
    }

    update_data.update(overrides)

    return update_data


def _assert_dept_update_rejected(
    response,
    expected_message
):
    """验证部门修改请求被业务拒绝"""

    response.raise_for_status()

    result = response.json()

    assert result.get("code") != 200, (
        f"部门修改本应失败，但接口返回成功：{result}"
    )

    assert expected_message in result.get("msg", ""), (
        f"错误提示不符合预期：{result}"
    )

    print(
        f"部门修改按预期被拒绝：{result.get('msg')}"
    )

    return result


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门修改")
@allure.title("修改部门基本信息并验证持久化")
def test_api_dept_update_basic_info(
    dept_api,
    api_dept_data
):

    dept_id = api_dept_data["deptId"]

    # 1. 查询修改前的部门详情
    with allure.step("查询部门原始信息"):

        before = _get_dept_detail(
            dept_api,
            dept_id
        )

    # 2. 构造修改数据
    updated_name = (
        f"{before['deptName']}_修改"
    )

    update_data = _build_dept_update_data(
        before,
        deptName=updated_name,
        orderNum=88,
        leader="API更新负责人",
        phone="13800138000",
        email="dept_api_test@example.com"
    )

    # 3. 调用部门修改接口
    with allure.step("修改部门基本信息"):

        response = dept_api.update_dept(
            update_data
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"修改部门失败：{result}"
        )

    # 4. 再次查询详情
    with allure.step("查询修改后的部门详情"):

        after = _get_dept_detail(
            dept_api,
            dept_id
        )

    # 5. 验证修改字段
    with allure.step("验证修改结果"):

        assert after["deptName"] == updated_name

        assert after["orderNum"] == 88

        assert after["leader"] == "API更新负责人"

        assert after["phone"] == "13800138000"

        assert after["email"] == "dept_api_test@example.com"

        # 基本信息修改不能改变部门层级
        assert (
            str(after["parentId"])
            == str(before["parentId"])
        )

        assert (
            after["ancestors"]
            == before["ancestors"]
        )

    print("\n部门基本信息修改验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门修改参数校验")
@allure.title("修改部门名称为已存在的同级名称")
def test_api_dept_update_duplicate_name(
    dept_api,
    create_api_dept
):

    # 1. 创建两个同级部门
    dept_a = create_api_dept(
        parent_id=103
    )

    dept_b = create_api_dept(
        parent_id=103
    )

    # 2. 查询部门 B 原始详情
    before_b = _get_dept_detail(
        dept_api,
        dept_b["deptId"]
    )

    # 3. 尝试将 B 修改成 A 的名称
    update_data = _build_dept_update_data(
        before_b,
        deptName=dept_a["deptName"]
    )

    with allure.step("修改为已经存在的同级部门名称"):

        response = dept_api.update_dept(
            update_data
        )

        _assert_dept_update_rejected(
            response,
            "部门名称已存在"
        )

    # 4. 验证部门 B 原始数据没有改变
    with allure.step("验证修改失败后原始数据保持不变"):

        after_b = _get_dept_detail(
            dept_api,
            dept_b["deptId"]
        )

        assert (
            after_b["deptName"]
            == before_b["deptName"]
        )

        assert (
            str(after_b["parentId"])
            == str(before_b["parentId"])
        )

    print("\n部门修改同级重名校验成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门修改参数校验")
@allure.title("禁止将部门设置为自己的上级")
def test_api_dept_update_self_as_parent(
    dept_api,
    api_dept_data
):

    dept_id = api_dept_data["deptId"]

    # 1. 查询原始详情
    before = _get_dept_detail(
        dept_api,
        dept_id
    )

    # 2. 将自己的 deptId 设置为 parentId
    update_data = _build_dept_update_data(
        before,
        parentId=dept_id
    )

    # 3. 调用修改接口
    with allure.step("尝试将自己设置为上级部门"):

        response = dept_api.update_dept(
            update_data
        )

        _assert_dept_update_rejected(
            response,
            "上级部门不能是自己"
        )

    # 4. 验证原始部门关系没有发生变化
    with allure.step("验证部门原始层级关系"):

        after = _get_dept_detail(
            dept_api,
            dept_id
        )

        assert (
            str(after["parentId"])
            == str(before["parentId"])
        )

        assert (
            after["ancestors"]
            == before["ancestors"]
        )

    print("\n部门禁止自引用验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门层级迁移")
@allure.title("迁移部门后同步更新全部子孙部门层级")
def test_api_dept_move_subtree_update_ancestors(
    dept_api,
    create_api_dept
):

    # 1. 创建两个父部门
    with allure.step("创建源父部门和目标父部门"):

        parent_a = create_api_dept(
            parent_id=103
        )

        parent_b = create_api_dept(
            parent_id=103
        )

    # 2. 在父部门 A 下创建三级子树
    with allure.step("创建需要迁移的三级部门结构"):

        moving_dept = create_api_dept(
            parent_id=parent_a["deptId"]
        )

        child_dept = create_api_dept(
            parent_id=moving_dept["deptId"]
        )

        grandchild_dept = create_api_dept(
            parent_id=child_dept["deptId"]
        )

    moving_id = moving_dept["deptId"]

    child_id = child_dept["deptId"]

    grandchild_id = grandchild_dept["deptId"]

    target_parent_id = parent_b["deptId"]

    # 3. 查询迁移前的数据
    with allure.step("获取迁移前的部门层级路径"):

        before_moving = _get_dept_detail(
            dept_api,
            moving_id
        )

        before_child = _get_dept_detail(
            dept_api,
            child_id
        )

        before_grandchild = _get_dept_detail(
            dept_api,
            grandchild_id
        )

        target_parent = _get_dept_detail(
            dept_api,
            target_parent_id
        )

    old_ancestors = before_moving["ancestors"]

    assert str(before_moving["parentId"]) == str(parent_a["deptId"])

    # 4. 构造部门迁移请求
    update_data = _build_dept_update_data(
        before_moving,
        parentId=target_parent_id
    )

    # 5. 执行部门迁移
    with allure.step("将移动部门迁移到目标父部门"):

        response = dept_api.update_dept(
            update_data
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"部门迁移失败：{result}"
        )

    # 6. 计算预期的新 ancestors
    new_ancestors = (
        f"{target_parent['ancestors']},"
        f"{target_parent_id}"
    )

    expected_child_ancestors = (
        f"{new_ancestors},{moving_id}"
    )

    expected_grandchild_ancestors = (
        f"{expected_child_ancestors},{child_id}"
    )

    # 7. 查询迁移后的三个部门
    with allure.step("重新查询迁移后的部门详情"):

        after_moving = _get_dept_detail(
            dept_api,
            moving_id
        )

        after_child = _get_dept_detail(
            dept_api,
            child_id
        )

        after_grandchild = _get_dept_detail(
            dept_api,
            grandchild_id
        )

    # 8. 验证移动部门
    with allure.step("验证移动部门的层级关系"):

        assert (
            str(after_moving["parentId"])
            == str(target_parent_id)
        )

        assert (
            after_moving["ancestors"]
            == new_ancestors
        )

    # 9. 验证子部门
    with allure.step("验证子部门 ancestors 同步更新"):

        assert (
            str(after_child["parentId"])
            == str(moving_id)
        )

        assert (
            after_child["ancestors"]
            == expected_child_ancestors
        )

    # 10. 验证孙部门
    with allure.step("验证孙部门 ancestors 同步更新"):

        assert (
            str(after_grandchild["parentId"])
            == str(child_id)
        )

        assert (
            after_grandchild["ancestors"]
            == expected_grandchild_ancestors
        )

    # 11. 确认旧路径已经不存在
    with allure.step("验证子孙部门不再保留旧层级路径"):

        assert old_ancestors not in after_child["ancestors"]

        assert old_ancestors not in after_grandchild["ancestors"]

    print("\n部门子树迁移成功")
    print("移动部门：", moving_id)
    print("子部门：", child_id)
    print("孙部门：", grandchild_id)
    print("新的 ancestors：", new_ancestors)
    print("全部子孙部门层级更新成功")

def _assert_dept_delete_rejected(
    response,
    expected_message
):
    """验证部门删除请求被业务拒绝"""

    response.raise_for_status()

    result = response.json()

    assert result.get("code") != 200, (
        f"部门删除本应失败，但接口返回成功：{result}"
    )

    assert expected_message in result.get("msg", ""), (
        f"错误提示不符合预期：{result}"
    )

    print(
        f"部门删除按预期被拒绝：{result.get('msg')}"
    )

    return result

@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门状态管理")
@allure.title("禁止停用存在正常子部门的部门")
def test_api_dept_disable_rejected_when_normal_child_exists(
    dept_api,
    create_api_dept
):

    # 1. 创建父部门和子部门
    parent = create_api_dept(parent_id=103)

    child = create_api_dept(
        parent_id=parent["deptId"]
    )

    # 2. 查询父部门详情
    parent_detail = _get_dept_detail(
        dept_api,
        parent["deptId"]
    )

    # 3. 尝试停用父部门
    update_data = _build_dept_update_data(
        parent_detail,
        status="1"
    )

    response = dept_api.update_dept(
        update_data
    )

    _assert_dept_update_rejected(
        response,
        "未停用的子部门"
    )

    # 4. 验证父部门仍然正常
    after = _get_dept_detail(
        dept_api,
        parent["deptId"]
    )

    assert str(after["status"]) == "0"

    # 5. 验证子部门没有受到影响
    child_after = _get_dept_detail(
        dept_api,
        child["deptId"]
    )

    assert str(child_after["status"]) == "0"

    print("\n正常子部门存在时禁止停用父部门：验证成功")

@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门状态管理")
@allure.title("启用子部门时自动启用上级部门")
def test_api_dept_enable_child_auto_enables_parent(
    dept_api,
    create_api_dept
):

    # 1. 创建正常父部门和子部门
    parent = create_api_dept(parent_id=103)

    child = create_api_dept(
        parent_id=parent["deptId"]
    )

    # 2. 先停用子部门
    child_detail = _get_dept_detail(
        dept_api,
        child["deptId"]
    )

    response = dept_api.update_dept(
        _build_dept_update_data(
            child_detail,
            status="1"
        )
    )

    response.raise_for_status()

    assert response.json().get("code") == 200

    # 3. 再停用父部门
    parent_detail = _get_dept_detail(
        dept_api,
        parent["deptId"]
    )

    response = dept_api.update_dept(
        _build_dept_update_data(
            parent_detail,
            status="1"
        )
    )

    response.raise_for_status()

    assert response.json().get("code") == 200

    # 4. 确认两个部门目前均已停用
    assert str(
        _get_dept_detail(
            dept_api,
            parent["deptId"]
        )["status"]
    ) == "1"

    assert str(
        _get_dept_detail(
            dept_api,
            child["deptId"]
        )["status"]
    ) == "1"

    # 5. 重新启用子部门
    child_detail = _get_dept_detail(
        dept_api,
        child["deptId"]
    )

    response = dept_api.update_dept(
        _build_dept_update_data(
            child_detail,
            status="0"
        )
    )

    response.raise_for_status()

    assert response.json().get("code") == 200

    # 6. 查询父子部门最终状态
    parent_after = _get_dept_detail(
        dept_api,
        parent["deptId"]
    )

    child_after = _get_dept_detail(
        dept_api,
        child["deptId"]
    )

    assert str(parent_after["status"]) == "0"

    assert str(child_after["status"]) == "0"

    print("\n启用子部门自动启用上级部门：验证成功")

@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门删除限制")
@allure.title("存在子部门或关联用户时禁止删除部门")
def test_api_dept_delete_protection_for_child_and_user(
    dept_api,
    user_api,
    create_api_dept,
    request
):

    # 1. 创建父部门和子部门
    parent = create_api_dept(parent_id=103)

    child = create_api_dept(
        parent_id=parent["deptId"]
    )

    parent_id = parent["deptId"]
    child_id = child["deptId"]

    # 2. 存在子部门时尝试删除父部门
    response = dept_api.delete_dept(
        parent_id
    )

    _assert_dept_delete_rejected(
        response,
        "存在下级部门"
    )

    # 验证父部门仍然存在
    _get_dept_detail(
        dept_api,
        parent_id
    )

    # 3. 删除子部门，准备测试用户关联限制
    response = dept_api.delete_dept(
        child_id
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"删除测试子部门失败：{result}"
    )

    # 4. 构造一个归属于父部门的测试用户
    user_data = ApiUserFactory.build(
        dept_id=parent_id
    )

    user_name = user_data["userName"]

    def find_test_user():
        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "userName": user_name
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        return [
            user for user in result.get("rows", [])
            if user.get("userName") == user_name
        ]

    # 5. 注册用户自动清理
    def cleanup_user():

        remaining_users = find_test_user()

        if len(remaining_users) > 1:
            raise RuntimeError(
                f"发现多条同名测试用户：{user_name}"
            )

        if not remaining_users:
            return

        user_id = remaining_users[0]["userId"]

        response = user_api.delete_user(
            user_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"测试用户清理失败：{result}"
        )

        assert not find_test_user(), (
            f"测试用户仍然存在：{user_name}"
        )

        print(f"\n测试用户清理成功：{user_name}")

    request.addfinalizer(cleanup_user)

    # 6. 创建关联用户
    response = user_api.add_user(
        user_data
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"创建部门关联用户失败：{result}"
    )

    matched_users = find_test_user()

    assert len(matched_users) == 1

    assert str(
        matched_users[0]["deptId"]
    ) == str(parent_id)

    # 7. 存在关联用户时尝试删除部门
    response = dept_api.delete_dept(
        parent_id
    )

    _assert_dept_delete_rejected(
        response,
        "部门存在用户"
    )

    # 8. 确认部门仍然存在
    _get_dept_detail(
        dept_api,
        parent_id
    )

    print("\n部门子节点及关联用户删除保护：验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("部门管理接口")
@allure.story("部门排序")
@allure.title("批量修改同级部门排序并验证结果")
def test_api_dept_batch_sort(
    dept_api,
    create_api_dept
):

    # 1. 创建两个同级测试部门
    with allure.step("创建两个同级测试部门"):

        dept_a = create_api_dept(
            parent_id=103
        )

        dept_b = create_api_dept(
            parent_id=103
        )

    dept_a_id = dept_a["deptId"]
    dept_b_id = dept_b["deptId"]

    # 2. 保存排序前的层级信息
    before_a = _get_dept_detail(
        dept_api,
        dept_a_id
    )

    before_b = _get_dept_detail(
        dept_api,
        dept_b_id
    )

    # 3. 批量修改排序
    with allure.step("批量修改两个部门的排序"):

        response = dept_api.update_dept_sort(
            [dept_a_id, dept_b_id],
            [80, 10]
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"部门批量排序失败：{result}"
        )

    # 4. 查询两个部门详情
    with allure.step("验证部门排序字段已经更新"):

        after_a = _get_dept_detail(
            dept_api,
            dept_a_id
        )

        after_b = _get_dept_detail(
            dept_api,
            dept_b_id
        )

        assert int(after_a["orderNum"]) == 80

        assert int(after_b["orderNum"]) == 10

    # 5. 验证排序没有改变部门层级关系
    with allure.step("验证排序不影响父子关系"):

        assert (
            str(after_a["parentId"])
            == str(before_a["parentId"])
        )

        assert (
            after_a["ancestors"]
            == before_a["ancestors"]
        )

        assert (
            str(after_b["parentId"])
            == str(before_b["parentId"])
        )

        assert (
            after_b["ancestors"]
            == before_b["ancestors"]
        )

    # 6. 查询同级部门列表，验证实际排列顺序
    with allure.step("验证部门列表排序结果"):

        response = dept_api.get_dept_list(
            params={
                "parentId": 103
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        dept_list = result.get("data")

        assert isinstance(dept_list, list)

        test_dept_ids = {
            str(dept_a_id),
            str(dept_b_id)
        }

        actual_order = [
            str(dept["deptId"])
            for dept in dept_list
            if str(dept["deptId"]) in test_dept_ids
        ]

        expected_order = [
            str(dept_b_id),
            str(dept_a_id)
        ]

        assert actual_order == expected_order, (
            f"部门排序不符合预期，"
            f"实际：{actual_order}，"
            f"预期：{expected_order}"
        )

    print("\n部门批量排序验证成功")
    print("排序靠前的部门：", dept_b_id)
    print("排序靠后的部门：", dept_a_id)
