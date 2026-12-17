
import pytest
import os
from api.login_api import LoginApi
from api.user_api import UserApi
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

