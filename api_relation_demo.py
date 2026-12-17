
from api.login_api import LoginApi


def print_dept(depts):
    """递归打印部门树"""

    for dept in depts:
        print(
            "部门ID：", dept.get("deptId"),
            "部门名称：", dept.get("deptName")
        )

        children = dept.get("children", [])
        if children:
            print_dept(children)


def main():

    login_api = LoginApi()

    try:
        login_api.login()

        # 1. 查询部门
        print("\n========== 部门列表 ==========")

        response = login_api.get("/system/dept/list")
        response.raise_for_status()

        result = response.json()
        assert result.get("code") == 200

        print_dept(result.get("data", []))

        # 2. 查询岗位
        print("\n========== 岗位列表 ==========")

        response = login_api.get("/system/post/list")
        response.raise_for_status()

        result = response.json()
        assert result.get("code") == 200

        for post in result.get("rows", []):
            print(
                "岗位ID：", post.get("postId"),
                "岗位名称：", post.get("postName")
            )

        # 3. 查询角色
        print("\n========== 角色列表 ==========")

        response = login_api.get("/system/role/list")
        response.raise_for_status()

        result = response.json()
        assert result.get("code") == 200

        for role in result.get("rows", []):
            print(
                "角色ID：", role.get("roleId"),
                "角色名称：", role.get("roleName")
            )

    finally:
        login_api.session.close()


if __name__ == "__main__":
    main()
