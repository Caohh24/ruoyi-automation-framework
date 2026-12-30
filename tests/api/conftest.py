from enum import verify

import pytest
import os
from api.login_api import LoginApi
from api.user_api import UserApi
from api.post_api import PostApi
from api.role_api import RoleApi
from api.dept_api import DeptApi
from factories.api_dept_factory import ApiDeptFactory
from factories.api_role_factory import ApiRoleFactory
from factories.api_post_factory import ApiPostFactory
from factories.api_user_factory import ApiUserFactory


@pytest.fixture(scope="function")
def login_api():
    """登录 API Fixture"""

    api = LoginApi()

    try:
        api.login()
        yield api

    finally:
        api.session.close()


@pytest.fixture(scope="function")
def user_api(login_api):
    """提供已经认证的 UserApi"""

    return UserApi(
        session=login_api.session
    )



@pytest.fixture(scope="function")
def api_user_data(user_api):
    """创建测试用户，并安全清理测试数据"""

    # 1. 生成唯一用户数据
    user_data = ApiUserFactory.build()

    user_name = user_data["userName"]
    user_id = None

    try:
        # 2. 新增用户
        response = user_api.add_user(user_data)
        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"新增用户失败：{result.get('msg')}"
        )

        # 3. 查询新增用户
        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "userName": user_name
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"查询用户失败：{result.get('msg')}"
        )

        # 4. 精确匹配唯一用户名
        matched_users = [
            user for user in result.get("rows", [])
            if user.get("userName") == user_name
        ]

        assert len(matched_users) == 1, (
            "无法唯一定位本次创建的测试用户"
        )

        # 5. 获取真实用户 ID
        user_id = matched_users[0]["userId"]
        user_data["userId"] = user_id

        yield user_data

    finally:

        # 是否保留测试数据
        keep_data = os.getenv("KEEP_API_TEST_DATA") == "1"

        if keep_data:
            print(
                f"\n保留测试用户：{user_name}"
            )
            print(
                f"用户ID：{user_id}"
            )

        else:
            # 原来的完整自动清理代码放在这里
            # 包括查询 userId、删除用户、验证删除结果
            # 6. 优先使用已获取的 userId
            # 如果获取 ID 失败，则通过唯一用户名重新查询
            if user_id is None:
                response = user_api.get_user_list(
                    params={
                        "pageNum": 1,
                        "pageSize": 10,
                        "userName": user_name
                    }
                )

                response.raise_for_status()

                result = response.json()

                matched_users = [
                    user for user in result.get("rows", [])
                    if user.get("userName") == user_name
                ]

                if len(matched_users) > 1:
                    raise RuntimeError(
                        "发现多条同名测试用户，停止自动删除"
                    )

                if matched_users:
                    user_id = matched_users[0]["userId"]

            # 7. 删除本次测试用户
            if user_id is not None:
                response = user_api.delete_user(user_id)
                response.raise_for_status()

                result = response.json()

                assert result.get("code") == 200, (
                    f"删除测试用户失败：{result.get('msg')}"
                )

                # 8. 再次查询，确认用户确实不存在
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

                remaining_users = [
                    user for user in result.get("rows", [])
                    if user.get("userName") == user_name
                ]

                assert not remaining_users, (
                    f"测试用户清理失败：{user_name}"
                )

            pass


@pytest.fixture(scope="function")
def api_user_for_delete(user_api):
    """创建专门用于删除测试的用户，并安全清理"""

    user_data = ApiUserFactory.build()
    user_name = user_data["userName"]

    try:
        # 1. 创建用户
        response = user_api.add_user(user_data)
        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"删除测试用户创建失败：{result}"
        )

        # 2. 查询真实 userId
        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "userName": user_name
            }
        )

        response.raise_for_status()
        result = response.json()

        matched_users = [
            user for user in result.get("rows", [])
            if user.get("userName") == user_name
        ]

        assert len(matched_users) == 1, (
            "无法唯一定位删除测试用户"
        )

        user_data["userId"] = matched_users[0]["userId"]

        # 3. 将用户数据交给测试用例
        yield user_data

    finally:
        # 4. 检查用户是否仍然存在
        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "userName": user_name
            }
        )

        response.raise_for_status()
        result = response.json()

        remaining_users = [
            user for user in result.get("rows", [])
            if user.get("userName") == user_name
        ]

        # 5. 只清理仍然存在的用户
        if remaining_users:
            user_id = remaining_users[0]["userId"]

            delete_response = user_api.delete_user(user_id)
            delete_response.raise_for_status()

            delete_result = delete_response.json()

            assert delete_result.get("code") == 200, (
                f"删除测试数据失败：{delete_result}"
            )


@pytest.fixture(scope="function")
def api_users_for_batch_delete(user_api):
    """创建两个用于批量删除的测试用户，并自动清理"""

    users = []

    try:
        # 1. 创建两个独立测试用户
        for _ in range(2):
            user_data = ApiUserFactory.build()
            users.append(user_data)

            response = user_api.add_user(user_data)
            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200, (
                f"创建批量删除测试用户失败：{result}"
            )

            # 2. 查询真实 userId
            response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 10,
                    "userName": user_data["userName"]
                }
            )

            response.raise_for_status()
            result = response.json()

            matched_users = [
                user for user in result.get("rows", [])
                if user.get("userName") == user_data["userName"]
            ]

            assert len(matched_users) == 1, (
                "无法唯一定位批量删除测试用户"
            )

            user_data["userId"] = matched_users[0]["userId"]

        # 3. 返回两个已经创建的用户
        yield users

    finally:
        # 4. 清理仍然存在的测试用户
        for user_data in users:
            response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 10,
                    "userName": user_data["userName"]
                }
            )

            response.raise_for_status()
            result = response.json()

            remaining_users = [
                user for user in result.get("rows", [])
                if user.get("userName") == user_data["userName"]
            ]

            if len(remaining_users) > 1:
                raise RuntimeError(
                    "发现多条同名测试用户，停止自动删除"
                )

            if remaining_users:
                user_id = remaining_users[0]["userId"]

                delete_response = user_api.delete_user(user_id)
                delete_response.raise_for_status()

                delete_result = delete_response.json()

                assert delete_result.get("code") == 200, (
                    f"批量删除测试数据清理失败：{delete_result}"
                )


@pytest.fixture(scope="function")
def api_user_without_role(user_api):
    """创建一个没有分配任何角色的测试用户"""

    # 1. 构造没有角色、没有岗位的测试用户
    user_data = ApiUserFactory.build(
        role_ids=[],
        post_ids=[]
    )

    user_name = user_data["userName"]
    user_id = None

    try:
        # 2. 使用管理员身份创建用户
        response = user_api.add_user(user_data)
        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"创建无角色用户失败：{result}"
        )

        # 3. 查询刚创建的用户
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

        matched_users = [
            user for user in result.get("rows", [])
            if user.get("userName") == user_name
        ]

        assert len(matched_users) == 1, (
            "无法唯一定位无角色测试用户"
        )

        # 4. 保存真实用户 ID
        user_id = matched_users[0]["userId"]
        user_data["userId"] = user_id

        print(
            f"\n无角色测试用户创建成功：{user_name}"
        )

        yield user_data

    finally:
        # 5. 测试结束后，由管理员清理测试用户
        if user_id is not None:

            delete_response = user_api.delete_user(
                user_id
            )

            delete_response.raise_for_status()
            delete_result = delete_response.json()

            assert delete_result.get("code") == 200, (
                f"无角色测试用户清理失败：{delete_result}"
            )

            print(
                f"无角色测试用户已清理：{user_name}"
            )


@pytest.fixture(scope="function")
def api_users_without_role(user_api):
    """创建两个没有角色的测试用户，并自动清理"""

    users = []

    try:
        # 1. 创建两个没有角色、没有岗位的用户
        for _ in range(2):

            user_data = ApiUserFactory.build(
                role_ids=[],
                post_ids=[]
            )

            users.append(user_data)

            response = user_api.add_user(user_data)
            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200, (
                f"创建批量授权测试用户失败：{result}"
            )

            # 2. 查询真实 userId
            response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 10,
                    "userName": user_data["userName"]
                }
            )

            response.raise_for_status()

            result = response.json()

            matched_users = [
                user for user in result.get("rows", [])
                if user.get("userName") == user_data["userName"]
            ]

            assert len(matched_users) == 1, (
                "无法唯一定位批量授权测试用户"
            )

            user_data["userId"] = matched_users[0]["userId"]

        print("\n批量授权测试用户创建成功")

        yield users

    finally:
        # 3. 清理两个测试用户
        for user_data in users:

            user_id = user_data.get("userId")

            # 创建成功但获取 ID 失败时，重新查询
            if user_id is None:

                response = user_api.get_user_list(
                    params={
                        "pageNum": 1,
                        "pageSize": 10,
                        "userName": user_data["userName"]
                    }
                )

                response.raise_for_status()

                result = response.json()

                matched_users = [
                    user for user in result.get("rows", [])
                    if user.get("userName") == user_data["userName"]
                ]

                assert len(matched_users) <= 1

                if matched_users:
                    user_id = matched_users[0]["userId"]

            if user_id is not None:

                response = user_api.delete_user(user_id)
                response.raise_for_status()

                result = response.json()

                assert result.get("code") == 200, (
                    f"批量授权测试用户清理失败：{result}"
                )

                print(
                    f"测试用户已清理：{user_data['userName']}"
                )


@pytest.fixture(scope="function")
def post_api(user_api):
    """提供已经认证的 PostApi"""

    return PostApi(
        session=user_api.session
    )



@pytest.fixture(scope="function")
def create_api_post(post_api, request):
    """按需创建多个测试岗位，并自动清理"""

    def find_posts(post_code):

        response = post_api.get_post_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "postCode": post_code
            }
        )

        assert response.status_code == 200

        result = response.json()

        assert result.get("code") == 200
        assert isinstance(result.get("rows"), list)

        return [
            post for post in result["rows"]
            if post.get("postCode") == post_code
        ]

    def create():

        # 1. 生成唯一岗位数据
        post_data = ApiPostFactory.build()
        post_code = post_data["postCode"]
        post_id = None

        # 确认生成的编码没有被已有岗位占用
        assert not find_posts(post_code), (
            f"测试岗位编码已存在：{post_code}"
        )

        # 2. 定义当前岗位的清理逻辑
        def cleanup():

            cleanup_id = post_id

            # 如果创建后未能获得 ID，
            # 则使用唯一编码和名称重新定位
            if cleanup_id is None:

                matches = [
                    post for post in find_posts(post_code)
                    if post.get("postName") == post_data["postName"]
                ]

                assert len(matches) <= 1, (
                    "无法安全定位需要清理的岗位"
                )

                if not matches:
                    return

                cleanup_id = matches[0]["postId"]

            # 查询岗位是否仍然存在
            response = post_api.get_post_detail(
                cleanup_id
            )

            assert response.status_code == 200

            result = response.json()

            assert result.get("code") == 200

            # 已经删除的岗位不再重复清理
            if result.get("data") is None:
                return

            # 3. 删除本次测试创建的岗位
            response = post_api.delete_post(
                cleanup_id
            )

            assert response.status_code == 200

            result = response.json()

            assert result.get("code") == 200, (
                f"测试岗位清理失败：{result}"
            )

            # 4. 验证岗位已经不存在
            response = post_api.get_post_detail(
                cleanup_id
            )

            assert response.status_code == 200

            result = response.json()

            assert result.get("code") == 200
            assert result.get("data") is None, (
                f"岗位仍然存在：{cleanup_id}"
            )

            print(f"\n测试岗位已清理：{cleanup_id}")

        # 5. 注册清理函数
        request.addfinalizer(cleanup)

        # 6. 调用新增接口
        response = post_api.add_post(post_data)

        assert response.status_code == 200

        result = response.json()

        assert result.get("code") == 200, (
            f"创建测试岗位失败：{result}"
        )

        # 7. 查询真实岗位 ID
        matched_posts = find_posts(post_code)

        assert len(matched_posts) == 1, (
            "无法唯一定位新建岗位"
        )

        post_id = matched_posts[0]["postId"]

        post_data["postId"] = post_id

        print(f"\n测试岗位创建成功：{post_id}")

        return post_data

    # 返回函数，而不是直接调用函数
    return create


@pytest.fixture(scope="function")
def api_post_data(create_api_post):
    """创建单个测试岗位，兼容之前的测试用例"""

    return create_api_post()


@pytest.fixture(scope="function")
def role_api(login_api):
    """提供已经认证的 RoleApi"""

    return RoleApi(
        session=login_api.session
    )


@pytest.fixture(scope="function")
def create_api_role(role_api, request):
    """角色创建工厂：支持自定义菜单，并通过 roleId 自动清理"""

    def find_role(role_name):
        """根据原始角色名称查询角色"""

        response = role_api.get_role_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "roleName": role_name
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"查询角色失败：{result}"
        )

        matched_roles = [
            role for role in result.get("rows", [])
            if role.get("roleName") == role_name
        ]

        if len(matched_roles) > 1:
            raise RuntimeError(
                f"发现多条同名测试角色：{role_name}"
            )

        return matched_roles[0] if matched_roles else None

    def create(menu_ids=None):

        # 1. 生成角色数据
        role_data = ApiRoleFactory.build(
            menu_ids=menu_ids
        )

        original_role_name = role_data["roleName"]

        # 保存稳定的角色 ID
        role_id = None

        # 2. 定义自动清理逻辑
        def cleanup():

            cleanup_id = role_id

            # 如果创建成功但未获取到 ID
            # 才通过原始名称尝试重新定位
            if cleanup_id is None:

                existing_role = find_role(
                    original_role_name
                )

                if existing_role is None:
                    return

                cleanup_id = existing_role["roleId"]

            # 3. 通过稳定的 roleId 查询角色
            response = role_api.get_role_detail(
                cleanup_id
            )

            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200, (
                f"清理前查询角色失败：{result}"
            )

            # 如果角色已经被删除，不重复清理
            if result.get("data") is None:
                return

            # 4. 根据 roleId 删除角色
            response = role_api.delete_role(
                cleanup_id
            )

            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200, (
                f"清理测试角色失败：{result}"
            )

            # 5. 再次通过 roleId 查询，确认删除成功
            verify_response = role_api.get_role_detail(
                cleanup_id
            )

            verify_response.raise_for_status()

            verify_result = verify_response.json()

            assert verify_result.get("code") == 200

            deleted_role = verify_result.get("data")

            assert (
                    deleted_role is None
                    or (
                        isinstance(deleted_role, dict)
                        and str(deleted_role.get("delFlag")) == "2"
                    )
            ), (
                f"测试角色仍然存在，"
                f"roleId={verify_result}"
            )

            print(
                f"\n测试角色清理成功：roleId={cleanup_id}"
            )

        # 6. 注册自动清理
        request.addfinalizer(cleanup)

        # 7. 创建角色
        response = role_api.add_role(
            role_data
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"新增测试角色失败：{result}"
        )

        # 8. 获取真实 roleId
        created_role = find_role(
            original_role_name
        )

        assert created_role is not None, (
            "新增成功，但无法查询到测试角色"
        )

        role_id = created_role["roleId"]

        role_data["roleId"] = role_id

        print(
            f"\n测试角色创建成功：{original_role_name}"
        )

        print(
            f"角色 ID：{role_id}"
        )

        print(
            f"关联菜单：{role_data['menuIds']}"
        )

        return role_data

    return create


@pytest.fixture(scope="function")
def api_role_data(create_api_role):
    """创建普通测试角色"""

    return create_api_role()


@pytest.fixture(scope="function")
def api_role_with_menu_data(role_api, create_api_role):
    """创建关联菜单的测试角色"""

    # 1. 获取系统菜单树
    response = role_api.get_menu_tree()
    response.raise_for_status()

    result = response.json()

    assert result.get("code") == 200, (
        f"获取菜单树失败：{result}"
    )

    menu_tree = result.get("data")

    assert isinstance(menu_tree, list) and menu_tree, (
        "系统菜单树为空，无法准备菜单关联数据"
    )

    # 2. 递归寻找一个有效菜单 ID
    def find_menu_id(nodes):

        for node in nodes:

            children = node.get("children") or []

            if children:
                child_id = find_menu_id(children)

                if child_id is not None:
                    return child_id

            if node.get("id") is not None:
                return int(node["id"])

        return None

    menu_id = find_menu_id(menu_tree)

    assert menu_id is not None, (
        "菜单树中没有找到有效菜单 ID"
    )

    # 3. 创建关联菜单的角色
    return create_api_role(
        menu_ids=[menu_id]
    )

@pytest.fixture(scope="function")
def dept_api(login_api):
    """提供已经认证的 DeptApi"""

    return DeptApi(
        session=login_api.session
    )


@pytest.fixture(scope="function")
def create_api_dept(dept_api, request):
    """创建部门工厂，并自动清理"""

    def find_dept(dept_name, parent_id=None):
        """根据部门名称和上级部门查询"""

        params = {
            "deptName": dept_name
        }

        if parent_id is not None:
            params["parentId"] = parent_id

        response = dept_api.get_dept_list(
            params=params
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        dept_list = result.get("data")

        assert isinstance(dept_list, list)

        matched_depts = [
            dept for dept in dept_list
            if (
                    dept.get("deptName") == dept_name
                    and (
                            parent_id is None
                            or str(dept.get("parentId")) == str(parent_id)
                    )
            )
        ]

        if len(matched_depts) > 1:
            raise RuntimeError(
                f"同一上级部门下发现多条同名部门：{dept_name}"
            )

        return (
            matched_depts[0]
            if matched_depts
            else None
        )

    def create(
            parent_id=103,
            status="0",
            dept_name=None
    ):

        # 1. 生成唯一部门数据
        dept_data = ApiDeptFactory.build(
            parent_id=parent_id,
            status=status,
            dept_name=dept_name
        )

        dept_name = dept_data["deptName"]
        parent_id = dept_data["parentId"]
        dept_id = None

        # 2. 定义自动清理逻辑
        def cleanup():

            cleanup_id = dept_id

            # 如果创建成功但没有获取到 ID，
            # 根据唯一部门名称重新查询
            if cleanup_id is None:

                existing_dept = find_dept(
                    dept_name,
                    parent_id
                )

                if existing_dept is None:
                    return

                cleanup_id = existing_dept["deptId"]

            # 3. 查询部门详情，判断是否还存在
            response = dept_api.get_dept_detail(
                cleanup_id
            )

            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200

            if result.get("data") is None:
                return

            # 4. 删除测试部门
            response = dept_api.delete_dept(
                cleanup_id
            )

            response.raise_for_status()

            result = response.json()

            assert result.get("code") == 200, (
                f"测试部门清理失败：{result}"
            )

            # 删除后，根据 deptId 验证部门已经不在正常部门列表中
            verify_response = dept_api.get_dept_list(
                params={
                    "deptId": cleanup_id
                }
            )

            verify_response.raise_for_status()

            verify_result = verify_response.json()

            assert verify_result.get("code") == 200

            remaining_depts = verify_result.get("data")

            assert isinstance(remaining_depts, list)

            remaining_ids = [
                str(dept.get("deptId"))
                for dept in remaining_depts
            ]

            assert str(cleanup_id) not in remaining_ids, (
                f"测试部门清理失败，部门仍然存在：{cleanup_id}"
            )

            print(
                f"\n测试部门清理成功：{cleanup_id}"
            )

        # 6. 注册后置清理
        request.addfinalizer(cleanup)

        # 7. 验证父部门存在且正常
        parent_response = dept_api.get_dept_detail(
            parent_id
        )

        parent_response.raise_for_status()

        parent_result = parent_response.json()

        assert parent_result.get("code") == 200

        parent_dept = parent_result.get("data")

        assert isinstance(parent_dept, dict), (
            f"测试父部门不存在：{parent_id}"
        )

        assert str(parent_dept.get("status")) == "0", (
            f"父部门已停用，无法创建子部门：{parent_id}"
        )

        # 8. 调用新增部门接口
        response = dept_api.add_dept(
            dept_data
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200, (
            f"创建测试部门失败：{result}"
        )

        # 9. 查询真实 deptId
        created_dept = find_dept(
            dept_name,
            parent_id
        )

        assert created_dept is not None, (
            "新增成功，但无法查询到测试部门"
        )

        dept_id = created_dept["deptId"]

        dept_data["deptId"] = dept_id

        print(
            f"\n测试部门创建成功：{dept_name}"
        )

        print(
            f"部门 ID：{dept_id}"
        )

        return dept_data

    return create


@pytest.fixture(scope="function")
def api_dept_data(create_api_dept):
    """创建单个测试部门"""

    return create_api_dept()
