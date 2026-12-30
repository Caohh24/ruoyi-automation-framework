
import pytest
import allure


def _query_role_rows(role_api, params=None):
    """统一查询角色列表并验证响应结构"""

    query_params = {
        "pageNum": 1,
        "pageSize": 100
    }

    if params:
        query_params.update(params)

    response = role_api.get_role_list(
        params=query_params
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"查询角色失败：{result}"
    )

    rows = result.get("rows")

    assert isinstance(rows, list), (
        f"角色列表 rows 应该是列表：{result}"
    )

    return result, rows


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色查询")
@allure.title("角色列表分页查询")
def test_api_role_list(
    role_api
):

    with allure.step("查询第一页角色列表"):

        result, rows = _query_role_rows(
            role_api,
            {
                "pageNum": 1,
                "pageSize": 3
            }
        )

    with allure.step("验证分页响应结构"):

        assert isinstance(result.get("total"), int)

        assert result["total"] >= len(rows)

        assert len(rows) <= 3

    with allure.step("验证角色基本字段"):

        for role in rows:

            required_fields = [
                "roleId",
                "roleName",
                "roleKey",
                "status"
            ]

            for field in required_fields:
                assert field in role

    print("\n角色分页查询成功")
    print("角色总数：", result["total"])
    print("当前页数量：", len(rows))


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "field",
    [
        "roleName",
        "roleKey"
    ],
    ids=[
        "search_by_role_name",
        "search_by_role_key"
    ]
)
@allure.feature("角色管理接口")
@allure.story("角色条件查询")
@allure.title("按{field}进行模糊查询")
def test_api_role_search_by_field(
    role_api,
    api_role_data,
    field
):

    role_id = api_role_data["roleId"]

    # 1. 获取查询字段的部分内容
    search_value = api_role_data[field][-6:]

    with allure.step(f"按照 {field} 进行模糊查询"):

        result, rows = _query_role_rows(
            role_api,
            {
                field: search_value
            }
        )

    # 2. 精确定位本次创建的测试角色
    with allure.step("验证目标角色是否被查询到"):

        matched_roles = [
            role
            for role in rows
            if role.get("roleId") == role_id
        ]

        assert len(matched_roles) == 1, (
            f"没有通过 {field} 找到目标角色：{result}"
        )

    # 3. 验证查询结果确实包含搜索关键字
    with allure.step("验证模糊匹配结果"):

        actual_value = matched_roles[0][field]

        assert search_value in actual_value

    print(f"\n{field} 模糊查询成功")
    print("搜索关键字：", search_value)
    print("查询结果：", matched_roles[0][field])


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色状态查询")
@allure.title("角色状态筛选及状态变化验证")
def test_api_role_status_filter(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 验证角色初始状态
    with allure.step("查询正常状态的角色"):

        result, rows = _query_role_rows(
            role_api,
            {
                "status": "0",
                "pageSize": 500
            }
        )

        active_roles = {
            role["roleId"]: role
            for role in rows
        }

        assert role_id in active_roles

        assert active_roles[role_id]["status"] == "0"

    # 2. 修改角色状态为停用
    with allure.step("将测试角色修改为停用"):

        response = role_api.change_role_status(
            {
                "roleId": role_id,
                "status": "1"
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"修改角色状态失败：{result}"
        )

    # 3. 查询停用角色
    with allure.step("验证停用状态查询结果"):

        result, rows = _query_role_rows(
            role_api,
            {
                "status": "1",
                "pageSize": 500
            }
        )

        disabled_roles = {
            role["roleId"]: role
            for role in rows
        }

        assert role_id in disabled_roles

        assert disabled_roles[role_id]["status"] == "1"

    # 4. 再次查询正常角色
    with allure.step("确认停用角色不再出现在正常列表"):

        result, rows = _query_role_rows(
            role_api,
            {
                "status": "0",
                "pageSize": 500
            }
        )

        active_role_ids = {
            role["roleId"]
            for role in rows
        }

        assert role_id not in active_role_ids

    print("\n角色状态筛选验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色日期查询")
@allure.title("根据角色创建日期范围查询")
def test_api_role_create_time_filter(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 查询角色详情，获取创建时间
    with allure.step("获取测试角色创建时间"):

        response = role_api.get_role_detail(
            role_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        detail = result.get("data")

        assert isinstance(detail, dict)

        create_time = detail.get("createTime")

        assert isinstance(create_time, str), (
            f"角色创建时间不存在：{detail}"
        )

        # 获取日期部分，例如 2026-12-29
        create_date = create_time[:10]

    # 2. 根据创建日期查询角色
    with allure.step("根据开始日期和结束日期查询"):

        result, rows = _query_role_rows(
            role_api,
            {
                "params[beginTime]": create_date,
                "params[endTime]": create_date,
                "pageSize": 500
            }
        )

    # 3. 确认当前角色在日期范围内
    with allure.step("验证目标角色出现在查询结果中"):

        matched_roles = [
            role
            for role in rows
            if role.get("roleId") == role_id
        ]

        assert len(matched_roles) == 1

        assert (
            matched_roles[0]["createTime"][:10]
            == create_date
        )

    print("\n角色创建日期查询成功")
    print("角色创建时间：", create_time)
    print("查询日期范围：", create_date)


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("角色详情")
@allure.title("根据角色 ID 查询完整角色信息")
def test_api_role_detail(
    role_api,
    api_role_data
):

    role_id = api_role_data["roleId"]

    # 1. 根据角色 ID 查询详情
    with allure.step("调用角色详情接口"):

        response = role_api.get_role_detail(
            role_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

    # 2. 获取详情数据
    with allure.step("检查角色详情数据结构"):

        detail = result.get("data")

        assert isinstance(detail, dict)

    # 3. 验证角色核心字段
    with allure.step("验证角色基本信息"):

        expected_fields = {
            "roleId": api_role_data["roleId"],
            "roleName": api_role_data["roleName"],
            "roleKey": api_role_data["roleKey"],
            "roleSort": api_role_data["roleSort"],
            "dataScope": api_role_data["dataScope"],
            "status": api_role_data["status"],
            "remark": api_role_data["remark"],
            "menuCheckStrictly": api_role_data[
                "menuCheckStrictly"
            ],
            "deptCheckStrictly": api_role_data[
                "deptCheckStrictly"
            ]
        }

        for field, expected_value in expected_fields.items():

            assert detail.get(field) == expected_value, (
                f"角色字段 {field} 不正确，"
                f"预期：{expected_value}，"
                f"实际：{detail.get(field)}"
            )

    print("\n角色详情查询成功")
    print("角色名称：", detail["roleName"])
    print("权限字符：", detail["roleKey"])
