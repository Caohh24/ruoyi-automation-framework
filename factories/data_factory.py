
from uuid import uuid4


def make_valid_user_data():
    """生成合法且唯一的用户测试数据"""

    suffix = uuid4().hex[:10]

    return {
        "nickname": f"自动化用户_{suffix[:6]}",
        "username": f"auto_{suffix}",
        "password": "Test@123456",
        "phone": "",
        "email": "",
        "department": "研发部门",
        "gender": "女",
        "status": "正常",
        "posts": ["项目经理", "普通员工"],
        "roles": ["普通角色"],
        "remark": "异常新增自动化测试"
    }


def make_valid_role_data():
    """生成合法且唯一的角色测试数据"""

    suffix = uuid4().hex[:8]

    return {
        "role_name": f"auto_role_{suffix}",
        "role_key": f"auto_role_{suffix}",
        "role_sort": 99,
        "status": "正常",
        "remark": "Web自动化测试角色"
    }


def make_valid_post_data():
    """生成合法且唯一的岗位测试数据"""

    suffix = uuid4().hex[:12]

    return {
        "post_name": f"auto_post_{suffix}",
        "post_code": f"autopost{suffix}",
        "post_sort": 99,
        "status": "正常",
        "remark": "Web自动化测试岗位"
    }


def make_valid_dept_data():
    """生成合法且唯一的部门测试数据"""

    suffix = uuid4().hex[:12]

    return {
        "parent_dept": "研发部门",
        "dept_name": f"auto_dept_{suffix}",
        "order_num": "99",
        "leader": f"auto_{suffix}",
        "phone": "13800138000",
        "email": f"dept_{suffix}@example.com",
        "status": "正常"
    }


def make_dept_family_data():
    """生成具有三级父子关系的测试部门数据"""

    parent_data = make_valid_dept_data()

    child_data = make_valid_dept_data()

    child_data["parent_dept"] = (
        parent_data["dept_name"]
    )

    grandchild_data = make_valid_dept_data()

    grandchild_data["parent_dept"] = (
        child_data["dept_name"]
    )

    return (
        parent_data,
        child_data,
        grandchild_data
    )
