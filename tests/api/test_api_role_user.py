
import pytest
import allure


def _get_role_user_rows(
    list_method,
    role_id,
    user_name
):
    """根据角色和用户名查询用户列表"""

    response = list_method(
        params={
            "pageNum": 1,
            "pageSize": 10,
            "roleId": role_id,
            "userName": user_name
        }
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"查询角色用户列表失败：{result}"
    )

    rows = result.get("rows")

    assert isinstance(rows, list), (
        f"用户列表格式异常：{result}"
    )

    return rows


def _find_user(rows, user_id):
    """根据 userId 精确查找用户"""

    return [
        user for user in rows
        if str(user.get("userId")) == str(user_id)
    ]


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("用户角色关联")
@allure.title("用户角色分配及取消授权完整流程")
def test_api_role_assign_and_cancel_user(
    role_api,
    api_role_data,
    api_user_without_role
):

    role_id = api_role_data["roleId"]

    user_id = api_user_without_role["userId"]

    user_name = api_user_without_role["userName"]

    print("\n========== 用户角色关联测试 ==========")
    print("角色 ID：", role_id)
    print("用户 ID：", user_id)
    print("用户名：", user_name)

    # 1. 查询未分配角色的用户
    with allure.step("查询未分配角色的用户"):

        unallocated_rows = _get_role_user_rows(
            role_api.get_unallocated_user_list,
            role_id,
            user_name
        )

        matched_users = _find_user(
            unallocated_rows,
            user_id
        )

        assert len(matched_users) == 1, (
            f"用户未出现在未分配列表：{user_name}"
        )

    # 2. 分配用户角色
    try:

        with allure.step("将测试用户分配给测试角色"):

            response = role_api.assign_users_to_role(
                role_id,
                [user_id]
            )

            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200, (
                f"用户角色分配失败：{result}"
            )

        # 3. 查询已分配角色的用户
        with allure.step("验证用户已经获得角色"):

            allocated_rows = _get_role_user_rows(
                role_api.get_allocated_user_list,
                role_id,
                user_name
            )

            matched_users = _find_user(
                allocated_rows,
                user_id
            )

            assert len(matched_users) == 1, (
                f"用户未出现在已分配列表：{user_name}"
            )

            print("\n用户角色分配成功")

    finally:

        # 4. 清理用户角色关联
        # 无论中间断言是否失败，都尝试检查并清理授权关系
        allocated_rows = _get_role_user_rows(
            role_api.get_allocated_user_list,
            role_id,
            user_name
        )

        remaining_users = _find_user(
            allocated_rows,
            user_id
        )

        if remaining_users:

            with allure.step("取消测试用户的角色授权"):

                response = role_api.cancel_user_from_role(
                    {
                        "userId": user_id,
                        "roleId": role_id
                    }
                )

                response.raise_for_status()

                result = response.json()

                assert result.get("code") == 200, (
                    f"取消角色授权失败：{result}"
                )

                print("\n用户角色授权已取消")

    # 5. 再次查询未分配用户列表
    with allure.step("验证用户已经恢复为未授权状态"):

        unallocated_rows = _get_role_user_rows(
            role_api.get_unallocated_user_list,
            role_id,
            user_name
        )

        matched_users = _find_user(
            unallocated_rows,
            user_id
        )

        assert len(matched_users) == 1, (
            f"取消授权后，用户没有恢复到未分配列表：{user_name}"
        )

    print("\n用户角色关联完整流程验证成功")
    print("====================================")



def _query_role_user_rows(
    list_method,
    role_id,
    user_data
):
    """根据角色 ID 和用户名查询用户"""

    response = list_method(
        params={
            "pageNum": 1,
            "pageSize": 10,
            "roleId": role_id,
            "userName": user_data["userName"]
        }
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"查询角色用户列表失败：{result}"
    )

    rows = result.get("rows")

    assert isinstance(rows, list), (
        f"用户列表格式异常：{result}"
    )

    return [
        user for user in rows
        if str(user.get("userId")) == str(user_data["userId"])
    ]


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("用户角色关联")
@allure.title("批量分配及取消多个用户的角色授权")
def test_api_role_batch_assign_and_cancel_users(
    role_api,
    api_role_data,
    api_users_without_role
):

    role_id = api_role_data["roleId"]

    user_ids = [
        user["userId"]
        for user in api_users_without_role
    ]

    print("\n========== 批量角色授权测试 ==========")
    print("角色 ID：", role_id)
    print("用户 ID 列表：", user_ids)

    # 1. 确认两个用户最初都未分配当前角色
    with allure.step("确认两个用户均未分配当前角色"):

        for user_data in api_users_without_role:

            rows = _query_role_user_rows(
                role_api.get_unallocated_user_list,
                role_id,
                user_data
            )

            assert len(rows) == 1, (
                f"用户不在未分配列表：{user_data['userName']}"
            )

    try:

        # 2. 一次性批量分配两个用户
        with allure.step("批量分配两个用户的角色"):

            response = role_api.assign_users_to_role(
                role_id,
                user_ids
            )

            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200, (
                f"批量角色授权失败：{result}"
            )

            print("\n批量授权接口执行成功")

        # 3. 验证两个用户都已经获得角色
        with allure.step("验证两个用户均已获得角色"):

            for user_data in api_users_without_role:

                rows = _query_role_user_rows(
                    role_api.get_allocated_user_list,
                    role_id,
                    user_data
                )

                assert len(rows) == 1, (
                    f"用户未成功获得角色：{user_data['userName']}"
                )

            print("两个用户均已出现在已分配列表")

    finally:

        # 4. 查询实际已经获得角色的用户
        allocated_user_ids = []

        for user_data in api_users_without_role:

            rows = _query_role_user_rows(
                role_api.get_allocated_user_list,
                role_id,
                user_data
            )

            if rows:
                allocated_user_ids.append(
                    user_data["userId"]
                )

        # 5. 一次性取消已经分配的用户
        if allocated_user_ids:

            with allure.step("批量取消用户角色授权"):

                response = role_api.cancel_users_from_role(
                    role_id,
                    allocated_user_ids
                )

                response.raise_for_status()

                result = response.json()

                assert result.get("code") == 200, (
                    f"批量取消角色授权失败：{result}"
                )

                print("\n批量取消授权成功")

    # 6. 验证两个用户重新回到未分配列表
    with allure.step("验证批量取消授权结果"):

        for user_data in api_users_without_role:

            rows = _query_role_user_rows(
                role_api.get_unallocated_user_list,
                role_id,
                user_data
            )

            assert len(rows) == 1, (
                f"取消授权后用户未恢复：{user_data['userName']}"
            )

    print("\n批量角色授权及取消授权完整流程验证成功")
    print("======================================")


def _assert_api_rejected(response, action):
    """验证接口请求被业务拒绝"""

    assert response.status_code == 200, (
        f"{action}发生HTTP异常："
        f"{response.status_code}，{response.text}"
    )

    result = response.json()

    assert result.get("code") != 200, (
        f"{action}本应失败，但接口返回成功：{result}"
    )

    print(f"{action}，接口按预期拒绝：{result}")


def _cleanup_role_user_relation(
    role_api,
    role_id,
    user_data
):
    """清理用户与角色之间的关联"""

    rows = _query_role_user_rows(
        role_api.get_allocated_user_list,
        role_id,
        user_data
    )

    if rows:

        response = role_api.cancel_user_from_role(
            {
                "userId": user_data["userId"],
                "roleId": role_id
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"测试关联清理失败：{result}"
        )

    # 再次确认关联不存在
    remaining_rows = _query_role_user_rows(
        role_api.get_allocated_user_list,
        role_id,
        user_data
    )

    assert not remaining_rows, (
        f"用户角色关联仍然存在：{user_data['userId']}"
    )


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("用户角色关联异常")
@allure.title("重复分配同一个角色")
def test_api_role_assign_duplicate_user(
    role_api,
    api_role_data,
    api_user_without_role
):

    role_id = api_role_data["roleId"]
    user_id = api_user_without_role["userId"]

    try:

        # 1. 第一次授权
        with allure.step("第一次分配角色"):

            response = role_api.assign_users_to_role(
                role_id,
                [user_id]
            )

            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200

        # 2. 重复授权
        with allure.step("重复分配相同角色"):

            response = role_api.assign_users_to_role(
                role_id,
                [user_id]
            )

            _assert_api_rejected(
                response,
                "重复分配角色"
            )

        # 3. 验证关联没有重复
        with allure.step("验证用户角色关联数量"):

            rows = _query_role_user_rows(
                role_api.get_allocated_user_list,
                role_id,
                api_user_without_role
            )

            assert len(rows) == 1, (
                f"重复授权后关联数量异常：{rows}"
            )

        print("\n重复授权异常场景验证成功")

    finally:

        _cleanup_role_user_relation(
            role_api,
            role_id,
            api_user_without_role
        )


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("用户角色关联异常")
@allure.title("取消从未分配角色的用户")
def test_api_role_cancel_unallocated_user(
    role_api,
    api_role_data,
    api_user_without_role
):

    role_id = api_role_data["roleId"]

    # 1. 直接取消一个不存在的关联
    with allure.step("取消未授权用户"):

        response = role_api.cancel_user_from_role(
            {
                "userId": api_user_without_role["userId"],
                "roleId": role_id
            }
        )

        _assert_api_rejected(
            response,
            "取消未授权用户"
        )

    # 2. 验证用户仍然没有获得角色
    with allure.step("验证用户关联状态没有改变"):

        allocated_rows = _query_role_user_rows(
            role_api.get_allocated_user_list,
            role_id,
            api_user_without_role
        )

        assert not allocated_rows

        unallocated_rows = _query_role_user_rows(
            role_api.get_unallocated_user_list,
            role_id,
            api_user_without_role
        )

        assert len(unallocated_rows) == 1

    print("\n取消未授权用户异常场景验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("用户角色关联异常")
@allure.title("重复取消同一个用户的角色授权")
def test_api_role_cancel_user_twice(
    role_api,
    api_role_data,
    api_user_without_role
):

    role_id = api_role_data["roleId"]

    user_id = api_user_without_role["userId"]

    try:

        # 1. 先建立关联
        with allure.step("分配用户角色"):

            response = role_api.assign_users_to_role(
                role_id,
                [user_id]
            )

            response.raise_for_status()

            assert response.json().get("code") == 200

        # 2. 第一次取消
        with allure.step("第一次取消授权"):

            response = role_api.cancel_user_from_role(
                {
                    "userId": user_id,
                    "roleId": role_id
                }
            )

            response.raise_for_status()

            assert response.json().get("code") == 200

        # 3. 第二次取消
        with allure.step("重复取消授权"):

            response = role_api.cancel_user_from_role(
                {
                    "userId": user_id,
                    "roleId": role_id
                }
            )

            _assert_api_rejected(
                response,
                "重复取消授权"
            )

        print("\n重复取消授权异常场景验证成功")

    finally:

        # 确保没有残留关联
        _cleanup_role_user_relation(
            role_api,
            role_id,
            api_user_without_role
        )

    # 4. 验证最终状态
    unallocated_rows = _query_role_user_rows(
        role_api.get_unallocated_user_list,
        role_id,
        api_user_without_role
    )

    assert len(unallocated_rows) == 1


@pytest.mark.api
@pytest.mark.regression
@allure.feature("角色管理接口")
@allure.story("用户角色关联异常")
@allure.title("使用无效用户ID取消角色授权")
def test_api_role_cancel_invalid_user_id(
    role_api,
    api_role_data,
    api_user_without_role
):

    role_id = api_role_data["roleId"]

    # 1. 使用不存在的 userId
    with allure.step("使用无效用户ID取消授权"):

        response = role_api.cancel_user_from_role(
            {
                "userId": -1,
                "roleId": role_id
            }
        )

        _assert_api_rejected(
            response,
            "无效用户ID取消授权"
        )

    # 2. 确认真实用户没有受到影响
    with allure.step("检查真实用户关联状态"):

        allocated_rows = _query_role_user_rows(
            role_api.get_allocated_user_list,
            role_id,
            api_user_without_role
        )

        assert not allocated_rows

        unallocated_rows = _query_role_user_rows(
            role_api.get_unallocated_user_list,
            role_id,
            api_user_without_role
        )

        assert len(unallocated_rows) == 1

    print("\n无效用户ID异常场景验证成功")

