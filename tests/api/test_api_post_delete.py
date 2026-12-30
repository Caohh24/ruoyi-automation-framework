
import allure
import pytest

from factories.api_user_factory import ApiUserFactory


def _get_post_detail(post_api, post_id):
    """获取岗位详情"""

    response = post_api.get_post_detail(post_id)

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"查询岗位详情失败：{result}"
    )

    return result.get("data")


def _assert_post_exists(post_api, post_id):
    """验证岗位存在"""

    detail = _get_post_detail(
        post_api,
        post_id
    )

    assert isinstance(detail, dict), (
        f"岗位应该存在：{post_id}"
    )

    assert detail.get("postId") == post_id

    return detail


def _assert_post_deleted(post_api, post_id):
    """验证岗位已经删除"""

    detail = _get_post_detail(
        post_api,
        post_id
    )

    assert detail is None, (
        f"岗位仍然存在：{post_id}"
    )


def _find_exact_users(user_api, user_name):
    """根据用户名精确查询用户"""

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


def _create_user_assigned_to_post(
    user_api,
    post_id,
    request
):
    """创建指定岗位的测试用户，并注册自动清理"""

    # 1. 生成关联指定岗位的用户数据
    user_data = ApiUserFactory.build(
        post_ids=[post_id]
    )

    user_name = user_data["userName"]

    def cleanup_user():
        """清理当前测试用户"""

        # 先查询用户是否仍然存在
        matched_users = _find_exact_users(
            user_api,
            user_name
        )

        # 用户已经被测试正文删除，不再重复删除
        if not matched_users:
            return

        assert len(matched_users) == 1, (
            f"发现多条同名测试用户：{user_name}"
        )

        user_id = matched_users[0]["userId"]

        # 删除用户
        response = user_api.delete_user(
            user_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"清理测试用户失败：{result}"
        )

        # 再次查询，确认用户已不存在
        remaining_users = _find_exact_users(
            user_api,
            user_name
        )

        assert not remaining_users, (
            f"测试用户仍然存在：{user_name}"
        )

        print(
            f"\n关联测试用户已清理：{user_name}"
        )

    # 2. 提前注册清理函数
    request.addfinalizer(cleanup_user)

    # 3. 新增用户
    response = user_api.add_user(
        user_data
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"创建关联用户失败：{result}"
    )

    # 4. 根据唯一用户名获取真实 userId
    matched_users = _find_exact_users(
        user_api,
        user_name
    )

    assert len(matched_users) == 1, (
        "无法唯一定位关联测试用户"
    )

    user_id = matched_users[0]["userId"]

    user_data["userId"] = user_id

    # 5. 查询用户详情，验证岗位关联
    response = user_api.get_user_detail(
        user_id
    )

    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200

    post_ids = result.get("postIds", [])

    assert post_id in post_ids, (
        f"用户岗位关联创建失败：{result}"
    )

    print(
        f"\n关联用户创建成功：{user_name}"
    )

    print(
        f"用户 ID：{user_id}，岗位 ID：{post_id}"
    )

    return user_data



@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("岗位删除")
@allure.title("删除未被用户使用的岗位")
def test_api_delete_unassigned_post(
    post_api,
    create_api_post
):

    # 1. 创建一个独立岗位
    post = create_api_post()

    post_id = post["postId"]

    # 2. 确认岗位存在
    with allure.step("确认测试岗位已经创建"):

        _assert_post_exists(
            post_api,
            post_id
        )

    # 3. 删除岗位
    with allure.step("删除未分配用户的岗位"):

        response = post_api.delete_post(
            post_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"删除岗位失败：{result}"
        )

    # 4. 查询详情，验证岗位已经删除
    with allure.step("确认岗位已经从数据库删除"):

        _assert_post_deleted(
            post_api,
            post_id
        )

    print(f"\n岗位删除成功：{post_id}")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("岗位关联约束")
@allure.title("删除已分配给用户的岗位应该失败")
def test_api_delete_assigned_post(
    post_api,
    user_api,
    create_api_post,
    request
):

    # 1. 创建岗位
    post = create_api_post()

    post_id = post["postId"]

    # 2. 创建关联这个岗位的用户
    user = _create_user_assigned_to_post(
        user_api,
        post_id,
        request
    )

    # 3. 确认用户与岗位关联成功
    with allure.step("验证用户岗位关联"):

        response = user_api.get_user_detail(
            user["userId"]
        )

        result = response.json()

        assert result.get("code") == 200

        assert post_id in result.get("postIds", [])

    # 4. 尝试删除已分配的岗位
    with allure.step("尝试删除已被用户使用的岗位"):

        response = post_api.delete_post(
            post_id
        )

        assert response.status_code == 200

        result = response.json()

        assert result.get("code") == 500, (
            f"已分配岗位不应该删除成功：{result}"
        )

        assert "已分配" in result.get("msg", "")

        assert "不能删除" in result.get("msg", "")

    # 5. 验证岗位仍然存在
    with allure.step("确认删除失败后岗位仍然存在"):

        _assert_post_exists(
            post_api,
            post_id
        )

    # 6. 验证用户岗位关联仍然存在
    with allure.step("确认用户岗位关联没有受到影响"):

        response = user_api.get_user_detail(
            user["userId"]
        )

        result = response.json()

        assert result.get("code") == 200

        assert post_id in result.get("postIds", [])

    print("\n岗位删除保护机制验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("跨模块关联解除")
@allure.title("删除关联用户后允许删除岗位")
def test_api_delete_user_then_post(
    post_api,
    user_api,
    create_api_post,
    request
):

    # 1. 创建岗位
    post = create_api_post()

    post_id = post["postId"]

    # 2. 创建关联用户
    user = _create_user_assigned_to_post(
        user_api,
        post_id,
        request
    )

    # 3. 验证关联存在
    assert post_id in (
        user_api.get_user_detail(
            user["userId"]
        ).json().get("postIds", [])
    )

    # 4. 先删除用户
    with allure.step("删除关联岗位的用户"):

        response = user_api.delete_user(
            user["userId"]
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"删除用户失败：{result}"
        )

    # 5. 验证用户已经不存在
    with allure.step("验证用户删除成功"):

        remaining_users = _find_exact_users(
            user_api,
            user["userName"]
        )

        assert not remaining_users

    # 6. 再删除岗位
    with allure.step("删除已经解除关联的岗位"):

        response = post_api.delete_post(
            post_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"解除关联后删除岗位失败：{result}"
        )

    # 7. 确认岗位已经删除
    with allure.step("确认岗位不存在"):

        _assert_post_deleted(
            post_api,
            post_id
        )

    print("\n先删除用户，再删除岗位，业务链路验证成功")


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("批量删除")
@allure.title("批量删除未被用户使用的岗位")
def test_api_batch_delete_unassigned_posts(
    post_api,
    create_api_post
):

    # 1. 一次创建三个岗位
    posts = [
        create_api_post()
        for _ in range(3)
    ]

    post_ids = [
        post["postId"]
        for post in posts
    ]

    # 2. 验证三个岗位全部存在
    with allure.step("确认三个岗位均已创建"):

        assert len(set(post_ids)) == 3

        for post_id in post_ids:

            _assert_post_exists(
                post_api,
                post_id
            )

    # 3. 执行批量删除
    with allure.step("提交批量删除请求"):

        response = post_api.delete_posts(
            post_ids
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"批量删除岗位失败：{result}"
        )

    # 4. 逐个验证岗位已经删除
    with allure.step("验证三个岗位全部删除"):

        for post_id in post_ids:

            _assert_post_deleted(
                post_api,
                post_id
            )

    print("\n批量删除成功：", post_ids)


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("批量删除关联约束")
@allure.title("批量删除包含已关联用户的岗位")
def test_api_batch_delete_with_assigned_post(
    post_api,
    user_api,
    create_api_post,
    request
):

    # 1. 创建三个岗位
    post_a = create_api_post()
    post_b = create_api_post()
    post_c = create_api_post()

    post_ids = [
        post_a["postId"],
        post_b["postId"],
        post_c["postId"]
    ]

    # 2. 只将岗位 C 分配给用户
    user = _create_user_assigned_to_post(
        user_api,
        post_c["postId"],
        request
    )

    # 3. 验证用户确实关联岗位 C
    with allure.step("确认岗位 C 已经被用户使用"):

        response = user_api.get_user_detail(
            user["userId"]
        )

        result = response.json()

        assert result.get("code") == 200

        assert post_c["postId"] in (
            result.get("postIds", [])
        )

    # 4. 一次性提交三个岗位的删除请求
    with allure.step("批量删除三个岗位"):

        response = post_api.delete_posts(
            post_ids
        )

        assert response.status_code == 200

        result = response.json()

        assert result.get("code") == 500, (
            f"包含关联岗位的批量删除不应该成功：{result}"
        )

        assert "已分配" in result.get("msg", "")

        assert "不能删除" in result.get("msg", "")

        assert post_c["postName"] in result.get("msg", "")

    # 5. 验证三个岗位全部仍然存在
    with allure.step("验证批量删除没有产生部分删除"):

        for post_id in post_ids:

            _assert_post_exists(
                post_api,
                post_id
            )

    # 6. 验证用户与岗位 C 的关联没有受到影响
    with allure.step("验证关联数据保持完整"):

        response = user_api.get_user_detail(
            user["userId"]
        )

        result = response.json()

        assert result.get("code") == 200

        assert post_c["postId"] in (
            result.get("postIds", [])
        )

    print("\n批量删除关联约束验证成功")
    print("三个岗位均保留：", post_ids)
