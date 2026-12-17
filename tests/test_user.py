
import json
import allure
import pytest

from utils.allure_decorators import allure_case
from uuid import uuid4
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.user_page import UserPage
from factories.data_factory import make_valid_user_data

pytestmark = [
    pytest.mark.ui,
    pytest.mark.regression
]

@allure_case(
    feature="用户管理模块",
    story="登录前置条件验证",
    title="验证Fixture自动登录成功"
)
def test_user_login_fixture(logged_in_driver):

    user_page = UserPage(logged_in_driver, timeout=10)

    assert user_page.is_system_menu_visible(), "系统管理菜单未正常显示"


def make_missing_username():
    """生成一个极不可能存在的用户名"""
    return f"zz{uuid4().hex[:12]}"

@allure_case(
    feature="用户管理模块",
    story="用户查询",
    title="查询已存在的用户名"
)
def test_search_existing_user(user_page):

    # 1. 确认初始列表已加载
    user_page.wait_for_usernames()

    # 2. 将表格切换为无数据状态
    user_page.search_by_username(make_missing_username())
    user_page.wait_for_empty_result()

    # 3. 查询已存在的用户
    user_page.search_by_username("admin")

    # 4. 等待查询结果
    usernames = user_page.wait_for_usernames()

    # 5. 结果断言
    assert "admin" in usernames, (
        f"未查询到admin，实际结果：{usernames}"
    )

    assert all(
        "admin" in name.casefold()
        for name in usernames
    ), f"存在不符合查询条件的用户：{usernames}"


@allure_case(
    feature="用户管理模块",
    story="用户查询",
    title="查询不存在的用户名"
)
def test_search_nonexistent_user(user_page):

    # 确认查询前列表有数据
    user_page.wait_for_usernames()

    # 执行查询
    username = make_missing_username()

    user_page.search_by_username(username)

    # 等待无数据状态
    user_page.wait_for_empty_result()

    # 获取查询结果
    usernames = user_page.get_usernames()

    # 结果断言
    assert usernames == [], (
        f"预期无用户数据，实际结果：{usernames}"
    )


@allure_case(
    feature="用户管理模块",
    story="用户查询",
    title="根据部分用户名进行模糊查询"
)
def test_search_fuzzy_username(user_page):

    user_page.wait_for_usernames()

    # 建立无数据的初始状态
    user_page.search_by_username(make_missing_username())
    user_page.wait_for_empty_result()

    # 执行模糊查询
    keyword = "adm"

    user_page.search_by_username(keyword)

    usernames = user_page.wait_for_usernames()

    # 验证查询到了已知用户
    assert "admin" in usernames

    # 验证所有查询结果都符合条件
    assert all(
        keyword.casefold() in name.casefold()
        for name in usernames
    ), f"模糊查询结果异常：{usernames}"


@allure_case(
    feature="用户管理模块",
    story="用户查询",
    title="重置用户查询条件"
)
def test_reset_search(user_page):

    # 1. 保存初始用户列表
    original_usernames = user_page.wait_for_usernames()

    # 2. 设置查询条件
    user_page.search_by_username(make_missing_username())
    user_page.wait_for_empty_result()

    # 3. 点击重置按钮
    user_page.reset_search()

    # 4. 等待列表恢复
    current_usernames = user_page.wait_for_usernames()

    # 5. 获取输入框当前值
    input_value = user_page.get_username_input_value()

    # 6. 验证输入框是否清空
    assert input_value == "", "用户名查询条件未清空"

    # 7. 验证用户列表是否恢复
    assert current_usernames == original_usernames, (
        f"用户列表未恢复，"
        f"原始数据：{original_usernames}，"
        f"当前数据：{current_usernames}"
    )


@allure_case(
    feature="用户管理模块",
    story="新增用户",
    title="验证新增用户弹窗打开与关闭"
)
def test_open_and_close_add_dialog(user_page):

    # 1. 打开新增用户弹窗
    user_page.open_add_dialog()

    # 2. 获取弹窗标题
    title = user_page.get_add_dialog_title()

    # 3. 验证弹窗标题
    assert title == "添加用户", (
        f"新增弹窗标题错误，实际标题：{title}"
    )

    # 4. 点击取消按钮
    user_page.cancel_add_user()

    # 5. 验证弹窗关闭
    assert user_page.wait_for_add_dialog_closed(), (
        "新增用户弹窗未正常关闭"
    )

@allure_case(
    feature="用户管理模块",
    story="新增用户",
    title="验证新增用户表单填写"
)
def test_fill_add_user_form(user_page):

    # 1. 准备测试数据
    expected_values = {
        "nickname": "自动化测试昵称",
        "username": "auto_user_5201",
        "password": "Test@123456",
        "phone": "13800138000"
    }

    # 2. 打开新增用户弹窗
    user_page.open_add_dialog()

    # 3. 填写新增用户表单
    user_page.fill_add_user_form(
        **expected_values
    )

    # 4. 获取实际填写的数据
    actual_values = user_page.get_add_user_form_values()

    # 5. 验证实际数据与预期数据是否一致
    assert actual_values == expected_values, (
        "新增用户表单填写结果与预期不一致"
    )

    # 6. 点击取消，避免提交数据库
    user_page.cancel_add_user()

    # 7. 等待弹窗关闭
    assert user_page.wait_for_add_dialog_closed(), (
        "新增用户弹窗未正常关闭"
    )

@allure_case(
    feature="用户管理模块",
    story="新增用户",
    title="验证归属部门选择"
)
def test_select_department(user_page):

    # 1. 准备预期数据
    expected_department = "研发部门"

    # 2. 打开新增用户弹窗
    user_page.open_add_dialog()

    # 3. 选择归属部门
    user_page.select_department(
        expected_department
    )

    # 4. 获取实际选中的部门
    actual_department = (
        user_page.get_selected_department()
    )

    # 5. 验证选择结果
    assert actual_department == expected_department, (
        f"归属部门选择错误，"
        f"预期：{expected_department}，"
        f"实际：{actual_department}"
    )

    # 6. 取消新增
    user_page.cancel_add_user()

    # 7. 等待弹窗关闭
    assert user_page.wait_for_add_dialog_closed()


@allure_case(
    feature="用户管理模块",
    story="新增用户",
    title="验证岗位多选功能"
)
def test_select_posts(user_page):

    # 1. 准备测试数据
    expected_posts = [
        "项目经理",
        "普通员工"
    ]

    # 2. 打开新增用户弹窗
    user_page.open_add_dialog()

    # 3. 选择岗位
    user_page.select_posts(expected_posts)

    # 4. 获取实际选中的岗位
    actual_posts = user_page.get_selected_posts()

    # 5. 验证选择结果
    assert set(actual_posts) == set(expected_posts), (
        f"岗位选择错误，"
        f"预期：{expected_posts}，"
        f"实际：{actual_posts}"
    )

    # 6. 再次选择相同岗位，验证不会取消已选项
    user_page.select_posts(expected_posts)

    actual_posts = user_page.get_selected_posts()

    assert set(actual_posts) == set(expected_posts), (
        f"重复调用后岗位选择结果错误：{actual_posts}"
    )

    # 7. 取消新增
    user_page.cancel_add_user()

    assert user_page.wait_for_add_dialog_closed()


@allure_case(
    feature="用户管理模块",
    story="新增用户",
    title="验证角色多选功能"
)
def test_select_roles(user_page):

    # 1. 准备测试数据
    expected_roles = [
        "普通角色",
        "测试角色"
    ]

    # 2. 打开新增用户弹窗
    user_page.open_add_dialog()

    # 3. 选择角色
    user_page.select_roles(expected_roles)

    # 4. 获取实际选中的角色
    actual_roles = user_page.get_selected_roles()

    # 5. 验证选择结果
    assert set(actual_roles) == set(expected_roles), (
        f"角色选择错误，"
        f"预期：{expected_roles}，"
        f"实际：{actual_roles}"
    )

    # 6. 取消新增
    user_page.cancel_add_user()

    assert user_page.wait_for_add_dialog_closed()


@allure_case(
    feature="用户管理模块",
    story="新增用户",
    title="验证用户性别选择与切换"
)
def test_select_gender(user_page):

    # 1. 打开新增用户弹窗
    user_page.open_add_dialog()

    # 2. 选择女性
    user_page.select_gender("女")

    # 3. 验证选中结果
    actual_gender = user_page.get_selected_gender()

    assert actual_gender == "女", (
        f"预期性别：女，实际性别：{actual_gender}"
    )

    # 4. 切换为男性
    user_page.select_gender("男")

    # 5. 验证切换结果
    actual_gender = user_page.get_selected_gender()

    assert actual_gender == "男", (
        f"预期性别：男，实际性别：{actual_gender}"
    )

    # 6. 取消新增
    user_page.cancel_add_user()

    assert user_page.wait_for_add_dialog_closed()


@allure_case(
    feature="用户管理模块",
    story="新增用户",
    title="验证用户状态默认值及状态切换"
)
def test_select_status(user_page):

    # 1. 打开新增用户弹窗
    user_page.open_add_dialog()

    # 2. 验证默认状态
    default_status = user_page.get_selected_status()

    assert default_status == "正常", (
        f"用户默认状态错误：{default_status}"
    )

    # 3. 切换为停用
    user_page.select_status("停用")

    actual_status = user_page.get_selected_status()

    assert actual_status == "停用", (
        f"预期状态：停用，实际状态：{actual_status}"
    )

    # 4. 重新切换为正常
    user_page.select_status("正常")

    actual_status = user_page.get_selected_status()

    assert actual_status == "正常", (
        f"预期状态：正常，实际状态：{actual_status}"
    )

    # 5. 取消新增
    user_page.cancel_add_user()

    assert user_page.wait_for_add_dialog_closed()


@allure_case(
    feature="用户管理模块",
    story="新增用户",
    title="验证新增用户完整表单填写"
)
def test_fill_complete_user_form(user_page):

    # 1. 准备完整的测试数据
    expected_data = {
        "nickname": "自动化测试用户",
        "username": "auto_user_001",
        "password": "Test@123456",
        "phone": "13800138000",
        "email": "auto_user@example.com",
        "department": "研发部门",
        "gender": "女",
        "status": "停用",
        "posts": ["项目经理", "普通员工"],
        "roles": ["普通角色"],
        "remark": "用于Web自动化测试的用户"
    }

    # 2. 打开新增用户弹窗
    user_page.open_add_dialog()

    # 3. 填写完整表单
    user_page.fill_complete_user_form(**expected_data)

    # 4. 获取实际表单数据
    actual_data = (
        user_page.get_complete_user_form_values()
    )

    # 5. 逐个验证字段
    for field, expected_value in expected_data.items():

        actual_value = actual_data[field]

        if field in ("posts", "roles"):

            assert sorted(actual_value) == sorted(expected_value), (
                f"{field}选择结果错误，"
                f"预期：{expected_value}，"
                f"实际：{actual_value}"
            )

        elif field == "password":

            assert actual_value == expected_value, (
                "密码输入结果不正确"
            )

        else:

            assert actual_value == expected_value, (
                f"{field}字段填写错误，"
                f"预期：{expected_value}，"
                f"实际：{actual_value}"
            )

    # 6. 取消新增
    user_page.cancel_add_user()

    # 7. 验证弹窗关闭
    assert user_page.wait_for_add_dialog_closed()



@allure_case(
    feature="用户管理模块",
    story="新增用户",
    title="正常新增用户"
)
def test_add_user_success(user_page, auto_user_data):

    # 步骤1：获取测试数据
    with allure.step("获取Fixture提供的测试用户数据"):

        user_data = auto_user_data

        username = user_data["username"]

        # 准备需要添加到报告的测试数据
        safe_user_data = {
            "username": user_data["username"],
            "nickname": user_data["nickname"],
            "department": user_data["department"],
            "gender": user_data["gender"],
            "status": user_data["status"]
        }

        # 将测试数据以JSON格式添加到Allure报告
        allure.attach(
            json.dumps(
                safe_user_data,
                ensure_ascii=False,
                indent=4
            ),
            name="本次新增用户测试数据",
            attachment_type=allure.attachment_type.JSON
        )

    # 步骤2：执行新增用户
    with allure.step("填写并提交新增用户"):

        message = user_page.add_user(user_data)

    # 步骤3：验证新增结果
    with allure.step("验证新增用户成功提示"):

        assert message == "新增成功", (
            f"新增用户失败，实际提示：{message}"
        )

    # 步骤4：验证弹窗关闭
    with allure.step("验证新增用户弹窗关闭"):

        assert user_page.wait_for_add_dialog_closed()

    # 步骤5：搜索新增用户
    with allure.step(f"根据用户名搜索用户：{username}"):

        user_page.search_by_username(username)

    # 步骤6：等待用户出现
    with allure.step("等待新增用户出现在列表中"):

        actual_usernames = (
            user_page.wait_for_user_in_table(username)
        )

    # 步骤7：验证查询结果
    with allure.step("验证用户列表包含新增用户"):

        assert username in actual_usernames, (
            f"新增用户未出现在列表中：{username}"
        )



@pytest.fixture(scope="function")
def auto_user_data(user_page):
    """生成测试用户数据，并在测试结束后自动清理"""

    # ==========================
    # Setup：准备测试数据
    # ==========================

    user_data = make_valid_user_data()

    username = user_data["username"]

    print(f"\n准备测试用户：{username}")

    try:

        # 将测试数据交给测试用例
        yield user_data

    finally:

        # ==========================
        # Teardown：清理测试数据
        # ==========================

        print(f"\n开始清理测试用户：{username}")

        # 1. 安全检查，只允许清理自动化测试用户
        if not username.startswith("auto_"):
            raise ValueError(
                f"禁止自动清理非测试用户：{username}"
            )

        # 2. 如果新增弹窗仍然打开，先关闭
        dialogs = user_page.find_elements(
            user_page.ADD_DIALOG
        )

        if any(dialog.is_displayed() for dialog in dialogs):

            user_page.cancel_add_user()

            user_page.wait_for_add_dialog_closed()

        # 3. 搜索本次测试用户
        user_page.search_by_username(username)

        # 4. 判断用户是否存在
        user_exists = user_page.wait_for_user_presence(
            username
        )

        # 5. 如果存在，则执行删除
        if user_exists:

            message = user_page.delete_user_by_username(
                username
            )

            assert "删除成功" in message, (
                f"测试数据清理失败：{message}"
            )

            print(f"测试用户清理成功：{username}")

        else:

            print(f"测试用户不存在，无需清理：{username}")



@allure_case(
    feature="用户管理模块",
    story="新增用户异常校验",
    title="新增用户前端校验：{field}"
)
@pytest.mark.parametrize(
    "field, invalid_value, expected_error",
    [
        pytest.param(
            "username",
            "",
            "用户名称不能为空",
            id="username_empty"
        ),

        pytest.param(
            "nickname",
            "",
            "用户昵称不能为空",
            id="nickname_empty"
        ),

        pytest.param(
            "username",
            "a",
            "用户名称长度必须介于 2 和 20 之间",
            id="username_too_short"
        ),

        pytest.param(
            "username",
            "a" * 21,
            "用户名称长度必须介于 2 和 20 之间",
            id="username_too_long"
        ),

        pytest.param(
            "phone",
            "12345",
            "请输入正确的手机号码",
            id="phone_invalid"
        ),

        pytest.param(
            "email",
            "test123",
            "请输入正确的邮箱地址",
            id="email_invalid"
        )
    ]
)
def test_add_user_form_validation(
        user_page,
        field,
        invalid_value,
        expected_error
):

    # 1. 生成合法的基础测试数据
    user_data = make_valid_user_data()

    # 2. 修改当前需要测试的异常字段
    user_data[field] = invalid_value

    # 3. 打开新增用户弹窗
    user_page.open_add_dialog()

    # 4. 填写完整表单
    user_page.fill_complete_user_form(**user_data)

    # 5. 确认异常数据确实已输入
    actual_value = user_page.get_value(
        user_page.ADD_FORM_INPUTS[field]
    )

    assert actual_value == invalid_value, (
        f"{field}测试数据填写错误"
    )

    # 6. 点击确定按钮
    user_page.click_add_submit()

    # 7. 获取对应字段的错误提示
    actual_error = user_page.get_form_error(field)

    # 8. 验证错误提示
    assert actual_error == expected_error, (
        f"{field}校验提示错误，"
        f"预期：{expected_error}，"
        f"实际：{actual_error}"
    )

    # 9. 验证弹窗仍然打开
    assert user_page.is_add_dialog_visible(), (
        "表单校验失败后弹窗被异常关闭"
    )

    # 10. 取消新增
    user_page.cancel_add_user()

    assert user_page.wait_for_add_dialog_closed()


@allure_case(
    feature="用户管理模块",
    story="新增用户异常校验",
    title="新增重复用户名失败"
)
def test_add_duplicate_username(user_page):

    # 1. 确认重复用户名确实存在
    user_page.wait_for_usernames()

    user_page.search_by_username("admin")

    usernames = user_page.wait_for_user_in_table(
        "admin"
    )

    assert "admin" in usernames

    # 2. 生成合法基础数据
    user_data = make_valid_user_data()

    # 3. 修改为已存在的用户名
    user_data["username"] = "admin"

    # 4. 执行新增操作
    message = user_page.add_user(user_data)

    # 5. 验证后端错误提示
    assert "登录账号已存在" in message, (
        f"重复用户名校验失败，"
        f"实际提示：{message}"
    )

    assert "admin" in message

    # 6. 验证新增弹窗没有关闭
    assert user_page.is_add_dialog_visible(), (
        "新增失败后弹窗被异常关闭"
    )

    # 7. 取消新增
    user_page.cancel_add_user()

    assert user_page.wait_for_add_dialog_closed()

@allure_case(
    feature="用户管理模块",
    story="删除用户",
    title="正常删除用户"
)
def test_delete_user_success(user_page, auto_user_data):

    # 1. 生成唯一测试数据
    user_data = auto_user_data

    username = user_data["username"]

    # 2. 创建测试用户
    add_message = user_page.add_user(user_data)

    assert add_message == "新增成功"

    # 3. 等待新增弹窗关闭
    assert user_page.wait_for_add_dialog_closed()

    # 4. 验证用户已经存在
    user_page.search_by_username(username)

    usernames = user_page.wait_for_user_in_table(
        username
    )

    assert username in usernames

    # 5. 执行删除业务
    delete_message = (
        user_page.delete_user_by_username(username)
    )

    # 6. 验证删除成功提示
    assert "删除成功" in delete_message, (
        f"删除用户失败，实际提示：{delete_message}"
    )

    # 7. 验证用户已经不存在
    assert user_page.wait_for_empty_result(), (
        f"用户删除后仍然存在：{username}"
    )
