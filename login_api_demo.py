
from api.login_api import LoginApi
from api.base_api import BaseApi


def main():

    login_api = LoginApi()

    try:
        # 1. 登录
        token = login_api.login()

        assert token, "Token 不应该为空"

        print("登录成功")

        # 2. 创建一个共享 Session 的 API 对象
        post_api = BaseApi(
            session=login_api.session
        )

        # 3. 查询岗位列表
        response = post_api.get(
            "/system/post/list",
            params={
                "pageNum": 1,
                "pageSize": 10
            }
        )

        response.raise_for_status()

        result = response.json()

        # 4. 验证业务结果
        assert result.get("code") == 200, (
            f"岗位查询失败：{result.get('msg')}"
        )

        assert isinstance(result.get("rows"), list)

        print("岗位查询成功")
        print("岗位总数：", result.get("total"))
        print("Token 共享验证成功")

    finally:
        login_api.session.close()


if __name__ == "__main__":
    main()
