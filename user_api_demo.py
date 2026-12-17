
from api.login_api import LoginApi
from api.user_api import UserApi


def main():

    login_api = LoginApi()

    try:
        # 1. 登录获取 Token
        login_api.login()

        # 2. 创建共享 Session 的 UserApi
        user_api = UserApi(
            session=login_api.session
        )

        # 3. 查询用户列表
        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 10
            }
        )

        # 4. 验证 HTTP 状态
        response.raise_for_status()

        # 5. 验证业务结果
        result = response.json()

        assert result.get("code") == 200, (
            f"用户查询失败：{result.get('msg')}"
        )

        # 6. 验证响应数据
        user_list = result.get("rows")

        assert isinstance(user_list, list)

        print("用户列表查询成功")
        print("用户总数：", result.get("total"))
        print("当前页数据条数：", len(user_list))

    finally:
        login_api.session.close()


if __name__ == "__main__":
    main()
