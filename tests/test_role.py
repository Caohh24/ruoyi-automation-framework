
import pytest
import allure

from uuid import uuid4
from pages.role_page import RolePage
from utils.allure_decorators import allure_case
from factories.data_factory import make_valid_role_data

pytestmark = [
    pytest.mark.ui,
    pytest.mark.regression
]


@allure_case(
    feature="角色管理模块",
    story="角色页面",
    title="验证角色管理页面正常打开"
)
def test_open_role_management(role_page):

    assert role_page.is_role_management_page(), (
        "角色管理页面未正常打开"
    )


@allure_case(
    feature="角色管理模块",
    story="角色查询",
    title="根据角色名称查询角色"
)
def test_search_existing_role(role_page):

    # 1. 等待初始列表加载
    role_page.wait_for_role_names()

    # 2. 输入角色名称并查询
    keyword = "普通角色"

    role_page.search_by_role_name(keyword)

    # 3. 等待查询结果更新
    actual_names = (
        role_page.wait_for_role_names(
            keyword=keyword
        )
    )

    # 4. 验证查询结果
    assert "普通角色" in actual_names

    assert all(
        keyword in name
        for name in actual_names
    ), f"查询结果异常：{actual_names}"


@allure_case(
    feature="角色管理模块",
    story="角色查询",
    title="重置角色查询条件"
)
def test_reset_role_search(role_page):

    # 1. 保存初始角色列表
    original_names = (
        role_page.wait_for_role_names()
    )

    # 2. 输入一个不存在的角色名称
    keyword = f"不存在的角色_{uuid4().hex[:8]}"

    role_page.search_by_role_name(keyword)

    # 3. 等待无数据状态
    assert role_page.wait_for_empty_result()

    # 4. 点击重置
    role_page.reset_search()

    # 5. 等待角色列表恢复
    current_names = (
        role_page.wait_for_role_names()
    )

    # 6. 验证查询框已清空
    assert (
        role_page.get_role_name_input_value() == ""
    ), "角色名称查询条件未清空"

    # 7. 验证角色列表恢复
    assert set(current_names) == set(original_names), (
        f"角色列表恢复异常，"
        f"原始数据：{original_names}，"
        f"当前数据：{current_names}"
    )



@allure_case(
    feature="角色管理模块",
    story="角色查询",
    title="根据权限字符查询角色"
)
def test_search_role_by_key(role_page):

    # 1. 等待初始角色列表加载
    with allure.step("等待角色列表加载"):

        role_page.wait_for_role_names()

    # 2. 根据权限字符查询
    with allure.step("输入权限字符common进行查询"):

        role_page.search_by_role_key("common")

    # 3. 获取查询结果
    with allure.step("获取权限字符查询结果"):

        actual_keys = (
            role_page.wait_for_role_keys("common")
        )

        actual_names = role_page.get_role_names()

    # 4. 验证查询结果
    with allure.step("验证查询结果正确"):

        assert actual_keys == ["common"]

        assert actual_names == ["普通角色"], (
            f"查询结果异常：{actual_names}"
        )



@allure_case(
    feature="角色管理模块",
    story="角色查询",
    title="验证角色状态筛选"
)
def test_filter_role_by_status(role_page):

    # 1. 获取初始角色数据
    with allure.step("获取初始角色列表及状态"):

        role_page.wait_for_role_names()

        baseline_records = (
            role_page.get_role_records()
        )

        assert baseline_records, "当前角色列表没有数据"

    # 2. 分别验证停用和正常状态
    status_cases = [
        ("停用", "false"),
        ("正常", "true")
    ]

    for status_label, expected_checked in status_cases:

        with allure.step(
            f"筛选{status_label}角色"
        ):

            # 根据初始数据计算预期结果
            expected_names = [
                record["role_name"]
                for record in baseline_records
                if record["status"] == expected_checked
            ]

            # 执行状态筛选
            role_page.search_by_role_status(
                status_label
            )

            # 验证查询结果
            if expected_names:

                actual_names = (
                    role_page.wait_for_role_names_equal(
                        expected_names
                    )
                )

                actual_records = (
                    role_page.get_role_records()
                )

                assert all(
                    record["status"] == expected_checked
                    for record in actual_records
                ), f"{status_label}状态筛选结果异常"

            else:

                assert role_page.wait_for_empty_result(), (
                    f"筛选{status_label}角色后，"
                    "预期没有数据"
                )

                actual_names = []

            assert set(actual_names) == set(expected_names), (
                f"{status_label}筛选结果不正确，"
                f"预期：{expected_names}，"
                f"实际：{actual_names}"
            )



@allure_case(
    feature="角色管理模块",
    story="角色查询",
    title="根据创建时间范围查询角色"
)
def test_search_role_by_create_time_range(role_page):

    # 1. 获取初始角色数据
    with allure.step("获取当前角色列表"):

        role_page.wait_for_role_names()

        baseline_records = (
            role_page.get_role_records()
        )

        assert baseline_records, "当前角色列表没有数据"

    # 2. 获取最新创建日期
    with allure.step("获取最新角色创建日期"):

        target_date = max(
            record["create_time"][:10]
            for record in baseline_records
        )

        expected_names = [
            record["role_name"]
            for record in baseline_records
            if record["create_time"].startswith(target_date)
        ]

    # 3. 按照日期范围查询
    with allure.step(
        f"查询{target_date}创建的角色"
    ):

        role_page.search_by_create_time_range(
            target_date,
            target_date
        )

    # 4. 获取查询结果
    with allure.step("验证日期范围查询结果"):

        actual_names = (
            role_page.wait_for_role_names_equal(
                expected_names
            )
        )

        actual_records = (
            role_page.get_role_records()
        )

    # 5. 验证结果
    with allure.step("验证角色创建日期符合查询范围"):

        assert set(actual_names) == set(expected_names)

        assert all(
            record["create_time"].startswith(target_date)
            for record in actual_records
        ), f"存在不符合日期范围的角色：{actual_records}"



@allure_case(
    feature="角色管理模块",
    story="新增角色",
    title="验证新增角色弹窗正常打开"
)
def test_open_add_role_dialog(role_page):

    # 1. 打开新增角色弹窗
    with allure.step("点击新增按钮"):

        role_page.open_add_role_dialog()

    # 2. 验证弹窗中的表单元素
    with allure.step("验证角色表单元素"):

        assert role_page.is_visible(
            role_page.ADD_ROLE_NAME_INPUT
        ), "角色名称输入框未显示"

        assert role_page.is_visible(
            role_page.ADD_ROLE_KEY_INPUT
        ), "权限字符输入框未显示"

        assert role_page.is_visible(
            role_page.ADD_ROLE_SORT_INPUT
        ), "角色顺序输入框未显示"

        assert role_page.is_visible(
            role_page.ADD_ROLE_STATUS_GROUP
        ), "角色状态选择框未显示"

        assert role_page.is_visible(
            role_page.ADD_ROLE_REMARK_INPUT
        ), "角色备注输入框未显示"

    # 3. 关闭弹窗
    with allure.step("取消新增角色"):

        assert role_page.cancel_add_role(), (
            "新增角色弹窗关闭失败"
        )


@allure_case(
    feature="角色管理模块",
    story="新增角色",
    title="验证新增角色完整表单填写"
)
def test_fill_add_role_form(role_page):

    # 1. 准备测试数据
    suffix = uuid4().hex[:8]

    expected_values = {
        "role_name": f"auto_role_{suffix}",
        "role_key": f"auto:role:{suffix}",
        "role_sort": "99",
        "status": "停用",
        "remark": "用于Web自动化测试的角色"
    }

    # 2. 打开新增角色弹窗
    with allure.step("打开新增角色弹窗"):

        role_page.open_add_role_dialog()

    # 3. 填写完整表单
    with allure.step("填写新增角色表单"):

        role_page.fill_add_role_form(
            **expected_values
        )

    # 4. 获取实际填写的数据
    with allure.step("获取表单实际数据"):

        actual_values = (
            role_page.get_add_role_form_values()
        )

    # 5. 验证每个字段
    with allure.step("验证表单数据正确"):

        assert actual_values == expected_values, (
            f"表单填写结果不一致，"
            f"预期：{expected_values}，"
            f"实际：{actual_values}"
        )

    # 6. 取消新增，不提交数据库
    with allure.step("取消新增角色"):

        assert role_page.cancel_add_role(), (
            "新增角色弹窗关闭失败"
        )


@pytest.fixture(scope="function")
def auto_role_data(role_page):
    """生成测试角色数据，并在测试结束后自动清理"""

    # ==========================
    # Setup：准备测试数据
    # ==========================

    role_data = make_valid_role_data()

    role_name = role_data["role_name"]

    print(f"\n准备测试角色：{role_name}")

    try:

        # 将测试数据交给测试用例
        yield role_data

    finally:

        # ==========================
        # Teardown：清理测试数据
        # ==========================

        print(f"\n开始清理测试角色：{role_name}")

        # 1. 安全检查
        if not role_name.startswith("auto_role_"):
            raise ValueError(
                f"禁止自动清理非测试角色：{role_name}"
            )

        # 2. 检查新增或修改弹窗是否仍然打开

        add_dialogs = role_page.find_elements(
            role_page.ADD_ROLE_DIALOG
        )

        edit_dialogs = role_page.find_elements(
            role_page.EDIT_ROLE_DIALOG
        )

        if any(
                dialog.is_displayed()
                for dialog in add_dialogs
        ):

            role_page.cancel_add_role()

        elif any(
                dialog.is_displayed()
                for dialog in edit_dialogs
        ):

            role_page.cancel_edit_role()

        # 3. 搜索本次测试角色
        role_page.search_by_role_name(role_name)

        # 4. 判断测试角色是否存在
        role_exists = role_page.wait_for_role_presence(
            role_name
        )

        # 5. 如果存在，执行删除
        if role_exists:

            message = role_page.delete_role_by_name(
                role_name
            )

            assert message and "删除成功" in message, (
                f"测试角色清理失败：{message}"
            )

            print(f"测试角色清理成功：{role_name}")

        else:

            print(f"测试角色不存在，无需清理：{role_name}")


@allure_case(
    feature="角色管理模块",
    story="新增角色",
    title="正常新增角色"
)
def test_add_role_success(role_page, auto_role_data):

    # 1. 获取Fixture提供的测试数据
    role_data = auto_role_data

    role_name = role_data["role_name"]

    # 2. 执行新增角色业务
    with allure.step("填写并提交新增角色"):

        message = role_page.add_role(role_data)

    # 3. 验证新增成功提示
    with allure.step("验证新增成功消息"):

        assert message == "新增成功", (
            f"新增角色失败，实际提示：{message}"
        )

    # 4. 验证新增弹窗关闭
    with allure.step("验证新增弹窗关闭"):

        assert role_page.wait_for_add_role_dialog_closed(), (
            "新增角色弹窗未正常关闭"
        )

    # 5. 根据角色名称搜索
    with allure.step("搜索本次新增的角色"):

        role_page.search_by_role_name(role_name)

        role_page.wait_for_role_in_table(role_name)

    # 6. 获取角色列表数据
    with allure.step("获取新增角色记录"):

        actual_records = role_page.get_role_records()

        target_records = [
            record
            for record in actual_records
            if record["role_name"] == role_name
        ]

    # 7. 验证角色信息
    with allure.step("验证新增角色信息正确"):

        assert len(target_records) == 1, (
            f"新增角色记录数量异常：{target_records}"
        )

        actual_role = target_records[0]

        assert actual_role["role_key"] == role_data["role_key"]

        assert actual_role["status"] == "true", (
            "新增角色状态不是正常"
        )

        assert actual_role["role_sort"] == str(
            role_data["role_sort"]
        )


@allure_case(
    feature="角色管理模块",
    story="角色权限分配",
    title="验证菜单权限节点选择"
)
def test_select_role_menu_node(role_page):

    # 1. 打开新增角色弹窗
    with allure.step("打开新增角色弹窗"):

        role_page.open_add_role_dialog()

    # 2. 等待菜单权限树加载
    with allure.step("等待菜单权限树加载"):

        role_page.wait_visible(
            role_page.ROLE_MENU_TREE
        )

        role_page.wait_for_menu_node("系统管理")

    # 3. 验证菜单节点初始状态
    with allure.step("验证系统管理节点初始未选中"):

        initial_state = (
            role_page.is_menu_node_checked("系统管理")
        )

        assert initial_state is False, (
            "系统管理节点初始状态异常，预期未选中"
        )

    # 4. 选择系统管理节点
    with allure.step("选择系统管理节点"):

        role_page.select_menu_node("系统管理")

    # 5. 验证节点选中状态
    with allure.step("验证系统管理节点已选中"):

        selected_state = (
            role_page.is_menu_node_checked("系统管理")
        )

        assert selected_state is True, (
            "系统管理节点选择失败"
        )

    # 6. 取消新增，不提交数据
    with allure.step("取消新增角色"):

        role_page.cancel_add_role()

        assert role_page.wait_for_add_role_dialog_closed(), (
            "新增角色弹窗关闭失败"
        )



@allure_case(
    feature="角色管理模块",
    story="角色权限分配",
    title="验证菜单权限树展开与折叠"
)
def test_expand_collapse_role_menu_tree(role_page):

    # 1. 打开新增角色弹窗
    with allure.step("打开新增角色弹窗"):

        role_page.open_add_role_dialog()

        role_page.wait_visible(
            role_page.ROLE_MENU_TREE
        )

        role_page.wait_for_menu_node("系统管理")

    # 2. 验证初始状态
    with allure.step("验证系统管理节点初始折叠"):

        assert not role_page.is_menu_node_expanded(
            "系统管理"
        )

    # 3. 点击展开
    with allure.step("展开菜单权限树"):

        role_page.click_menu_expand()

        assert role_page.wait_for_menu_node_expanded(
            "系统管理",
            True
        )

    # 4. 点击折叠
    with allure.step("折叠菜单权限树"):

        role_page.click_menu_expand()

        assert role_page.wait_for_menu_node_expanded(
            "系统管理",
            False
        )

    # 5. 关闭弹窗
    with allure.step("取消新增角色"):

        role_page.cancel_add_role()

        assert role_page.wait_for_add_role_dialog_closed()


@allure_case(
    feature="角色管理模块",
    story="角色权限分配",
    title="验证菜单权限树全选与全不选"
)
def test_select_all_role_menu_nodes(role_page):

    # 1. 打开新增角色弹窗
    with allure.step("打开新增角色弹窗"):

        role_page.open_add_role_dialog()

        role_page.wait_visible(
            role_page.ROLE_MENU_TREE
        )

        role_page.click_menu_expand()

        role_page.wait_for_menu_node_expanded(
            "系统管理",
            True
        )

    # 2. 执行全选
    with allure.step("选择全部菜单权限"):

        role_page.click_menu_select_all()

    # 3. 验证全选结果
    with allure.step("验证菜单节点全部选中"):

        assert role_page.is_menu_control_checked(
            role_page.MENU_SELECT_ALL_CHECKBOX
        )

        assert role_page.is_menu_node_checked(
            "系统管理"
        )

        assert role_page.is_menu_node_checked(
            "用户管理"
        )

    # 4. 执行全不选
    with allure.step("取消全部菜单权限"):

        role_page.click_menu_select_all()

    # 5. 验证全不选结果
    with allure.step("验证菜单节点全部取消"):

        assert not role_page.is_menu_control_checked(
            role_page.MENU_SELECT_ALL_CHECKBOX
        )

        assert not role_page.is_menu_node_checked(
            "系统管理"
        )

        assert not role_page.is_menu_node_checked(
            "用户管理"
        )

    # 6. 关闭弹窗
    with allure.step("取消新增角色"):

        role_page.cancel_add_role()

        assert role_page.wait_for_add_role_dialog_closed()


@allure_case(
    feature="角色管理模块",
    story="角色权限分配",
    title="验证菜单权限父子联动"
)
def test_role_menu_parent_child_linkage(role_page):

    # 1. 打开新增角色弹窗
    with allure.step("打开新增角色弹窗"):

        role_page.open_add_role_dialog()

        role_page.wait_visible(
            role_page.ROLE_MENU_TREE
        )

        role_page.click_menu_expand()

        role_page.wait_for_menu_node_expanded(
            "系统管理",
            True
        )

    # 2. 验证父子联动默认开启
    with allure.step("验证父子联动默认选中"):

        assert role_page.is_menu_control_checked(
            role_page.MENU_PARENT_CHILD_CHECKBOX
        )

    # 3. 选择子节点
    with allure.step("选择用户管理子节点"):

        role_page.select_menu_node("用户管理")

    # 4. 验证父节点半选中
    with allure.step("验证系统管理父节点半选中"):

        assert role_page.is_menu_node_indeterminate(
            "系统管理"
        ), "父子联动未生效，父节点没有进入半选状态"

    # 5. 取消子节点
    with allure.step("取消用户管理子节点"):

        role_page.select_menu_node("用户管理")

    # 6. 关闭父子联动
    with allure.step("关闭父子联动"):

        role_page.click_menu_parent_child()

        assert not role_page.is_menu_control_checked(
            role_page.MENU_PARENT_CHILD_CHECKBOX
        )

    # 7. 再次选择子节点
    with allure.step("关闭联动后重新选择用户管理"):

        role_page.select_menu_node("用户管理")

    # 8. 验证父节点不受影响
    with allure.step("验证父节点保持未选中状态"):

        assert not role_page.is_menu_node_checked(
            "系统管理"
        )

        assert not role_page.is_menu_node_indeterminate(
            "系统管理"
        )

    # 9. 取消新增
    with allure.step("取消新增角色"):

        role_page.cancel_add_role()

        assert role_page.wait_for_add_role_dialog_closed()


@allure_case(
    feature="角色管理模块",
    story="角色权限分配",
    title="验证父节点选中后子节点同步选中"
)
def test_parent_node_selects_all_children(role_page):

    # 1. 打开新增角色弹窗
    with allure.step("打开新增角色弹窗"):

        role_page.open_add_role_dialog()

        role_page.wait_visible(
            role_page.ROLE_MENU_TREE
        )

    # 2. 展开系统管理
    with allure.step("展开系统管理节点"):

        role_page.click_menu_expand()

        role_page.wait_for_menu_node_expanded(
            "系统管理",
            True
        )

    # 3. 选择父节点
    with allure.step("选择系统管理父节点"):

        role_page.select_menu_node("系统管理")

    # 4. 获取全部选中节点
    with allure.step("获取所有选中的菜单节点"):

        checked_nodes = set(
            role_page.get_checked_menu_nodes()
        )

    # 5. 验证父节点和子节点
    with allure.step("验证父子节点均已选中"):

        expected_nodes = {
            "系统管理",
            "用户管理",
            "角色管理"
        }

        assert expected_nodes.issubset(
            checked_nodes
        ), (
            f"父子节点选中异常，"
            f"预期至少包含：{expected_nodes}，"
            f"实际：{checked_nodes}"
        )

    # 6. 验证父节点不是半选中
    with allure.step("验证父节点完全选中"):

        half_checked_nodes = set(
            role_page.get_half_checked_menu_nodes()
        )

        assert "系统管理" not in half_checked_nodes

    # 7. 关闭弹窗
    with allure.step("取消新增角色"):

        role_page.cancel_add_role()

        assert role_page.wait_for_add_role_dialog_closed()


@allure_case(
    feature="角色管理模块",
    story="角色权限分配",
    title="验证半选中菜单节点获取"
)
def test_get_half_checked_role_menu_nodes(role_page):

    # 1. 打开新增角色弹窗
    with allure.step("打开新增角色弹窗"):

        role_page.open_add_role_dialog()

        role_page.wait_visible(
            role_page.ROLE_MENU_TREE
        )

    # 2. 展开系统管理
    with allure.step("展开系统管理节点"):

        role_page.click_menu_expand()

        role_page.wait_for_menu_node_expanded(
            "系统管理",
            True
        )

    # 3. 只选择用户管理
    with allure.step("选择用户管理子节点"):

        role_page.select_menu_node("用户管理")

    # 4. 获取完全选中节点
    with allure.step("获取完全选中节点"):

        checked_nodes = set(
            role_page.get_checked_menu_nodes()
        )

    # 5. 获取半选中节点
    with allure.step("获取半选中节点"):

        half_checked_nodes = set(
            role_page.get_half_checked_menu_nodes()
        )

    # 6. 验证节点状态
    with allure.step("验证父子节点状态正确"):

        assert "用户管理" in checked_nodes

        assert "系统管理" in half_checked_nodes

        assert "系统管理" not in checked_nodes

    # 7. 关闭弹窗
    with allure.step("取消新增角色"):

        role_page.cancel_add_role()

        assert role_page.wait_for_add_role_dialog_closed()


@allure_case(
    feature="角色管理模块",
    story="角色权限分配",
    title="验证新增角色菜单权限保存及回显"
)
def test_add_role_with_menu_permissions(
        role_page,
        auto_role_data
):

    # 1. 获取唯一测试数据
    role_data = auto_role_data

    role_name = role_data["role_name"]

    expected_menu_names = {
        "系统管理",
        "用户管理",
        "角色管理"
    }

    # 2. 新增角色并分配菜单权限
    with allure.step("新增角色并分配系统管理权限"):

        message = role_page.add_role_with_menu_permissions(
            role_data,
            ["系统管理"]
        )

        assert message == "新增成功", (
            f"角色新增失败，实际提示：{message}"
        )

    # 3. 验证新增弹窗关闭
    with allure.step("验证新增弹窗正常关闭"):

        assert role_page.wait_for_add_role_dialog_closed(), (
            "新增角色弹窗未正常关闭"
        )

    # 4. 重新打开角色修改窗口
    with allure.step("打开新增角色的修改窗口"):

        role_page.open_edit_role_dialog(role_name)

    # 5. 展开菜单权限树
    with allure.step("展开系统管理节点"):
        role_page.expand_menu_node("系统管理")

        role_page.wait_for_menu_node("用户管理")

        role_page.wait_for_menu_node("角色管理")

    # 6. 获取修改窗口中的菜单节点状态
    with allure.step("获取菜单权限回显状态"):

        actual_states = (
            role_page.get_menu_node_states()
        )

    # 7. 验证菜单权限是否正确保存
    with allure.step("验证父节点及子节点权限回显"):

        actual_checked_nodes = {
            name
            for name, state in actual_states.items()
            if state["checked"]
        }

        assert expected_menu_names.issubset(
            actual_checked_nodes
        ), (
            f"菜单权限回显异常，"
            f"预期包含：{expected_menu_names}，"
            f"实际选中：{actual_checked_nodes}"
        )

        # 验证三个目标节点均不是半选状态
        for menu_name in expected_menu_names:

            assert not actual_states[menu_name]["indeterminate"], (
                f"{menu_name} 节点不应处于半选状态"
            )

    # 8. 关闭修改窗口
    with allure.step("关闭修改角色窗口"):

        assert role_page.cancel_edit_role(), (
            "修改角色弹窗关闭失败"
        )



@allure_case(
    feature="角色管理模块",
    story="角色权限修改",
    title="修改角色菜单权限并验证保存结果"
)
def test_edit_role_menu_permissions(
        role_page,
        auto_role_data
):

    # 1. 获取测试角色数据
    role_data = auto_role_data

    role_name = role_data["role_name"]

    # 2. 创建具有系统管理权限的测试角色
    with allure.step("创建初始角色并分配系统管理权限"):

        message = role_page.add_role_with_menu_permissions(
            role_data,
            ["系统管理"]
        )

        assert message == "新增成功"

        assert role_page.wait_for_add_role_dialog_closed()

    # 3. 打开修改角色窗口
    with allure.step("打开测试角色修改窗口"):

        role_page.open_edit_role_dialog(role_name)

    # 4. 展开系统管理节点
    with allure.step("展开系统管理菜单"):

        role_page.expand_menu_node("系统管理")

        role_page.wait_for_menu_node("用户管理")
        role_page.wait_for_menu_node("角色管理")

    # 5. 验证初始权限
    with allure.step("验证原有菜单权限"):

        assert role_page.is_menu_node_checked("用户管理")

        assert role_page.is_menu_node_checked("角色管理")

    # 6. 取消角色管理菜单权限
    with allure.step("取消角色管理菜单权限"):

        role_page.set_menu_node_checked(
            "角色管理",
            False
        )

        assert not role_page.is_menu_node_checked(
            "角色管理"
        )

        assert role_page.is_menu_node_checked(
            "用户管理"
        )

    # 7. 验证父节点半选状态
    with allure.step("验证系统管理父节点半选状态"):

        parent_state = role_page.get_menu_node_state(
            "系统管理"
        )

        assert parent_state["indeterminate"], (
            f"系统管理节点应处于半选状态：{parent_state}"
        )

    # 8. 保存修改
    with allure.step("提交角色权限修改"):

        message = role_page.submit_edit_role()

        assert message == "修改成功", (
            f"角色修改失败，实际提示：{message}"
        )

        assert role_page.wait_invisible(
            role_page.EDIT_ROLE_DIALOG
        )

    # 9. 重新打开修改窗口
    with allure.step("重新打开修改窗口验证权限"):

        role_page.open_edit_role_dialog(role_name)

        role_page.expand_menu_node("系统管理")

    # 10. 验证权限保存结果
    with allure.step("验证修改后的菜单权限"):

        assert role_page.is_menu_node_checked(
            "用户管理"
        ), "用户管理权限不应被取消"

        assert not role_page.is_menu_node_checked(
            "角色管理"
        ), "角色管理权限取消后不应重新选中"

    # 11. 关闭修改窗口
    with allure.step("关闭修改角色窗口"):

        assert role_page.cancel_edit_role()


@allure_case(
    feature="角色管理模块",
    story="角色权限修改",
    title="取消修改后验证原有菜单权限不变"
)
def test_cancel_edit_role_menu_permissions(
        role_page,
        auto_role_data
):

    # 1. 获取测试角色数据
    role_data = auto_role_data

    role_name = role_data["role_name"]

    # 2. 创建具有系统管理权限的角色
    with allure.step("创建测试角色"):

        message = role_page.add_role_with_menu_permissions(
            role_data,
            ["系统管理"]
        )

        assert message == "新增成功"

        assert role_page.wait_for_add_role_dialog_closed()

    # 3. 打开修改窗口
    with allure.step("打开修改角色窗口"):

        role_page.open_edit_role_dialog(role_name)

        role_page.expand_menu_node("系统管理")

    # 4. 修改菜单权限
    with allure.step("临时取消角色管理菜单权限"):

        role_page.set_menu_node_checked(
            "角色管理",
            False
        )

        assert not role_page.is_menu_node_checked(
            "角色管理"
        )

    # 5. 点击取消
    with allure.step("取消角色权限修改"):

        assert role_page.cancel_edit_role()

    # 6. 重新打开修改窗口
    with allure.step("重新打开角色修改窗口"):

        role_page.open_edit_role_dialog(role_name)

        role_page.expand_menu_node("系统管理")

    # 7. 验证原有权限没有发生变化
    with allure.step("验证原有菜单权限仍然存在"):

        assert role_page.is_menu_node_checked(
            "用户管理"
        ), "用户管理权限发生异常变化"

        assert role_page.is_menu_node_checked(
            "角色管理"
        ), "取消修改后，原有角色管理权限丢失"

    # 8. 关闭修改窗口
    with allure.step("关闭修改窗口"):

        assert role_page.cancel_edit_role()


@allure_case(
    feature="角色管理模块",
    story="修改角色",
    title="正常修改角色基本信息"
)
def test_edit_role_basic_info(
        role_page,
        auto_role_data
):

    # 1. 获取测试角色数据
    role_data = auto_role_data

    role_name = role_data["role_name"]

    # 2. 创建初始测试角色
    with allure.step("新增初始测试角色"):

        message = role_page.add_role(role_data)

        assert message == "新增成功"

        assert role_page.wait_for_add_role_dialog_closed()

    # 3. 准备修改数据
    update_data = {
        "role_key": f"updated_{role_data['role_key']}",
        "role_sort": 88,
        "status": "停用",
        "remark": "自动化修改后的角色备注"
    }

    # 4. 修改角色基本信息
    with allure.step("修改角色基本信息"):

        message = role_page.edit_role_basic_info(
            role_name,
            update_data
        )

        assert message == "修改成功", (
            f"角色修改失败，实际提示：{message}"
        )

    # 5. 验证修改弹窗关闭
    with allure.step("验证修改弹窗正常关闭"):

        assert role_page.wait_invisible(
            role_page.EDIT_ROLE_DIALOG
        )

    # 6. 查询修改后的角色
    with allure.step("查询修改后的测试角色"):

        role_page.search_by_role_name(role_name)

        role_page.wait_for_role_in_table(role_name)

    # 7. 获取角色列表数据
    with allure.step("获取修改后的角色记录"):

        records = role_page.get_role_records()

        target_records = [
            record
            for record in records
            if record["role_name"] == role_name
        ]

        assert len(target_records) == 1, (
            f"测试角色记录数量异常：{target_records}"
        )

        actual_record = target_records[0]

    # 8. 验证列表中的修改结果
    with allure.step("验证角色列表数据"):

        assert actual_record["role_key"] == (
            update_data["role_key"]
        )

        assert actual_record["role_sort"] == str(
            update_data["role_sort"]
        )

        assert actual_record["status"] == "false", (
            "角色状态修改失败，预期为停用"
        )

    # 9. 重新打开修改窗口
    with allure.step("重新打开修改窗口验证数据回显"):

        role_page.open_edit_role_dialog(role_name)

    # 10. 获取修改窗口中的实际数据
    with allure.step("获取修改后的表单数据"):

        actual_values = (
            role_page.get_edit_role_form_values()
        )

    # 11. 验证表单数据
    with allure.step("验证修改后的表单数据"):

        expected_values = {
            "role_name": role_name,
            **update_data
        }

        expected_values["role_sort"] = str(
            expected_values["role_sort"]
        )

        assert actual_values == expected_values, (
            f"修改后的角色数据回显异常，"
            f"预期：{expected_values}，"
            f"实际：{actual_values}"
        )

    # 12. 关闭修改窗口
    with allure.step("关闭修改角色窗口"):

        assert role_page.cancel_edit_role()



@allure_case(
    feature="角色管理模块",
    story="删除角色",
    title="正常删除角色"
)
def test_delete_role_success(
        role_page,
        auto_role_data
):

    # 1. 获取唯一测试数据
    role_data = auto_role_data
    role_name = role_data["role_name"]

    # 2. 创建测试角色
    with allure.step("创建待删除的测试角色"):

        add_message = role_page.add_role(role_data)

        assert add_message == "新增成功", (
            f"测试角色创建失败：{add_message}"
        )

        assert role_page.wait_for_add_role_dialog_closed()

    # 3. 查询并确认角色存在
    with allure.step("确认测试角色已经存在"):

        role_page.search_by_role_name(role_name)

        assert role_page.wait_for_role_presence(role_name), (
            f"未查询到待删除角色：{role_name}"
        )

    # 4. 删除测试角色
    with allure.step("执行角色删除操作"):

        delete_message = (
            role_page.delete_role_by_name(role_name)
        )

        assert delete_message == "删除成功", (
            f"角色删除失败：{delete_message}"
        )

    # 5. 验证删除后列表无数据
    with allure.step("验证删除后列表无数据"):

        assert role_page.wait_for_empty_result()

    # 6. 重置查询条件，恢复角色列表
    with allure.step("重置查询并等待角色列表加载"):

        role_page.reset_search()

        role_page.wait_for_role_names()

    # 7. 重新查询已删除角色
    with allure.step("重新查询已删除的角色"):

        role_page.search_by_role_name(role_name)

        assert role_page.wait_for_empty_result(), (
            f"删除后重新查询仍然存在角色：{role_name}"
        )

    # 8. 验证最终记录为空
    with allure.step("验证角色记录已经不存在"):

        records = role_page.get_role_records()

        assert records == [], (
            f"角色删除后仍然存在记录：{records}"
        )



@allure_case(
    feature="角色管理模块",
    story="新增角色异常校验",
    title="新增角色必填项校验"
)
@pytest.mark.parametrize(
    "field, invalid_value, expected_error",
    [
        pytest.param(
            "role_name",
            "",
            "角色名称不能为空",
            id="role_name_empty"
        ),

        pytest.param(
            "role_key",
            "",
            "权限字符不能为空",
            id="role_key_empty"
        )
    ]
)
def test_add_role_required_fields(
        role_page,
        auto_role_data,
        field,
        invalid_value,
        expected_error
):

    allure.dynamic.title(
        f"新增角色必填项校验：{expected_error}"
    )

    # 1. 准备合法的基础测试数据
    with allure.step("准备新增角色测试数据"):

        role_data = auto_role_data.copy()

        # 只修改当前需要测试的异常字段
        role_data[field] = invalid_value

    # 2. 打开新增角色弹窗
    with allure.step("打开新增角色弹窗"):

        role_page.open_add_role_dialog()

    # 3. 填写新增角色表单
    with allure.step("填写包含异常字段的角色表单"):

        role_page.fill_add_role_form(**role_data)

    # 4. 确认异常字段填写正确
    with allure.step(f"验证异常字段：{field}"):

        actual_value = role_page.get_value(
            role_page.ADD_ROLE_FORM_INPUTS[field]
        )

        assert actual_value == invalid_value, (
            f"{field}异常数据填写失败，"
            f"实际值：{actual_value}"
        )

    # 5. 点击确定按钮
    with allure.step("提交新增角色表单"):

        role_page.click_add_role_submit()

    # 6. 获取错误提示
    with allure.step("获取指定字段的错误提示"):

        actual_error = (
            role_page.get_role_form_error(field)
        )

    # 7. 验证错误提示
    with allure.step("验证必填项校验结果"):

        assert actual_error == expected_error, (
            f"{field}校验提示错误，"
            f"预期：{expected_error}，"
            f"实际：{actual_error}"
        )

    # 8. 验证新增弹窗仍然显示
    with allure.step("验证新增角色弹窗未关闭"):

        assert role_page.is_visible(
            role_page.ADD_ROLE_DIALOG
        ), "表单校验失败后弹窗被异常关闭"

    # 9. 取消新增角色
    with allure.step("取消新增并关闭弹窗"):

        assert role_page.cancel_add_role(), (
            "新增角色弹窗关闭失败"
        )



@allure_case(
    feature="角色管理模块",
    story="新增角色异常校验",
    title="新增重复角色名称失败"
)
def test_add_duplicate_role_name(
        role_page,
        auto_role_data
):

    # 1. 获取唯一测试角色数据
    role_data = auto_role_data

    role_name = role_data["role_name"]

    # 2. 先创建一个已经存在的角色
    with allure.step("创建已存在的角色"):

        create_message = role_page.add_role(
            role_data
        )

        assert create_message == "新增成功", (
            f"初始角色创建失败：{create_message}"
        )

        assert role_page.wait_for_add_role_dialog_closed()

    # 3. 准备重复角色数据
    with allure.step("准备重复角色名称测试数据"):

        duplicate_role_data = role_data.copy()

        # 保留相同角色名称
        duplicate_role_data["role_name"] = role_name

        # 使用不同的权限字符，避免干扰名称重复校验
        duplicate_role_data["role_key"] = (
            f"{role_data['role_key']}_dup"
        )

        assert (
            duplicate_role_data["role_key"]
            != role_data["role_key"]
        )

    # 4. 提交重复角色名称
    with allure.step("提交重复角色名称"):

        duplicate_message = role_page.add_role(
            duplicate_role_data
        )

    # 5. 验证后端错误消息
    with allure.step("验证角色名称重复错误提示"):

        expected_message = (
            f"新增角色'{role_name}'失败，角色名称已存在"
        )

        assert duplicate_message == expected_message, (
            f"重复角色名称校验失败，"
            f"预期：{expected_message}，"
            f"实际：{duplicate_message}"
        )

    # 6. 验证新增弹窗仍然打开
    with allure.step("验证新增失败后弹窗仍然打开"):

        assert role_page.is_visible(
            role_page.ADD_ROLE_DIALOG
        ), "重复角色名称提交失败后，新增弹窗异常关闭"

    # 7. 取消第二次新增
    with allure.step("取消重复角色新增"):

        assert role_page.cancel_add_role(), (
            "取消新增角色失败"
        )

    # 8. 验证原有角色仍然存在
    with allure.step("验证原始角色没有受到影响"):

        role_page.search_by_role_name(role_name)

        assert role_page.wait_for_role_presence(
            role_name
        ), f"原始角色意外消失：{role_name}"



@allure_case(
    feature="角色管理模块",
    story="新增角色异常校验",
    title="新增重复权限字符失败"
)
def test_add_duplicate_role_key(
        role_page,
        auto_role_data
):

    # 1. 获取唯一测试数据
    role_data = auto_role_data

    role_name = role_data["role_name"]
    role_key = role_data["role_key"]

    # 第二个角色使用不同的名称
    duplicate_role_name = f"{role_name}_key_dup"

    try:

        # 2. 创建第一个角色
        with allure.step("创建已有权限字符的角色"):

            message = role_page.add_role(role_data)

            assert message == "新增成功", (
                f"初始角色创建失败：{message}"
            )

            assert role_page.wait_for_add_role_dialog_closed()

        # 3. 准备第二个角色的数据
        with allure.step("准备重复权限字符测试数据"):

            duplicate_role_data = role_data.copy()

            # 角色名称必须唯一
            duplicate_role_data["role_name"] = (
                duplicate_role_name
            )

            # 权限字符与第一个角色相同
            duplicate_role_data["role_key"] = role_key

            assert (
                duplicate_role_data["role_name"]
                != role_name
            )

            assert (
                duplicate_role_data["role_key"]
                == role_key
            )

        # 4. 提交重复权限字符
        with allure.step("提交重复权限字符的角色"):

            duplicate_message = role_page.add_role(
                duplicate_role_data
            )

        # 5. 验证后端错误消息
        with allure.step("验证角色权限重复错误提示"):

            expected_message = (
                f"新增角色'{duplicate_role_name}'失败，角色权限已存在"
            )

            assert duplicate_message == expected_message, (
                f"权限字符重复校验失败，"
                f"预期：{expected_message}，"
                f"实际：{duplicate_message}"
            )

        # 6. 验证新增弹窗仍然打开
        with allure.step("验证新增失败后弹窗仍然打开"):

            assert role_page.is_visible(
                role_page.ADD_ROLE_DIALOG
            ), "权限字符重复后新增弹窗异常关闭"

        # 7. 取消第二次新增
        with allure.step("取消重复权限字符新增"):

            assert role_page.cancel_add_role(), (
                "取消新增角色失败"
            )

        # 8. 验证第二个角色没有被创建
        with allure.step("验证第二个角色不存在"):

            role_page.search_by_role_name(
                duplicate_role_name
            )

            assert not role_page.wait_for_role_presence(
                duplicate_role_name
            ), (
                f"重复权限字符的角色不应被创建："
                f"{duplicate_role_name}"
            )

        # 9. 验证第一个角色仍然存在
        with allure.step("验证原始角色没有受到影响"):

            role_page.search_by_role_name(role_name)

            assert role_page.wait_for_role_presence(
                role_name
            ), f"原始角色意外消失：{role_name}"

    finally:

        # 10. 安全清理：
        # 如果系统错误地允许重复权限字符，
        # 必须清理第二个角色，避免残留测试数据。

        add_dialogs = role_page.find_elements(
            role_page.ADD_ROLE_DIALOG
        )

        if any(
            dialog.is_displayed()
            for dialog in add_dialogs
        ):
            role_page.cancel_add_role()

        role_page.search_by_role_name(
            duplicate_role_name
        )

        if role_page.wait_for_role_presence(
            duplicate_role_name
        ):

            cleanup_message = role_page.delete_role_by_name(
                duplicate_role_name
            )

            assert cleanup_message and "删除成功" in cleanup_message, (
                f"意外创建的角色清理失败：{cleanup_message}"
            )



@allure_case(
    feature="角色管理模块",
    story="角色状态修改",
    title="取消角色状态修改后恢复原有状态"
)
def test_role_status_switch_cancel(
        role_page,
        auto_role_data
):

    # 1. 获取唯一测试数据
    role_data = auto_role_data

    role_name = role_data["role_name"]

    # 2. 创建正常状态的测试角色
    with allure.step("创建正常状态的测试角色"):

        message = role_page.add_role(role_data)

        assert message == "新增成功", (
            f"测试角色创建失败：{message}"
        )

        assert role_page.wait_for_add_role_dialog_closed()

    # 3. 搜索并确认目标角色存在
    with allure.step("查询本次新增的测试角色"):

        role_page.search_by_role_name(role_name)

        role_page.wait_for_role_in_table(role_name)

    # 4. 获取并验证初始状态
    with allure.step("验证角色初始状态为正常"):

        original_status = (
            role_page.get_role_switch_status(
                role_name
            )
        )

        assert original_status == "true", (
            f"角色初始状态异常：{original_status}"
        )

    try:

        # 5. 点击状态开关
        with allure.step("点击状态开关尝试停用角色"):

            role_page.click_role_status_switch(
                role_name
            )

        # 6. 验证确认弹窗内容
        with allure.step("验证角色停用确认提示"):

            confirm_message = (
                role_page.get_role_status_confirm_message()
            )

            assert "停用" in confirm_message, (
                f"状态修改提示异常：{confirm_message}"
            )

            assert role_name in confirm_message, (
                f"确认弹窗中的角色名称错误：{confirm_message}"
            )

        # 7. 验证前端开关临时变为停用
        with allure.step("验证开关临时变为停用状态"):

            assert role_page.wait_for_role_switch_status(
                role_name,
                "false"
            )

    finally:

        # 8. 取消状态修改
        # 即使弹窗断言失败，也尝试关闭确认弹窗，
        # 避免影响后续Fixture的数据清理。

        with allure.step("取消角色状态修改"):

            dialogs = role_page.find_elements(
                role_page.ROLE_STATUS_CONFIRM_DIALOG
            )

            if any(
                dialog.is_displayed()
                for dialog in dialogs
            ):

                assert role_page.cancel_role_status_change()

    # 9. 验证取消后状态恢复
    with allure.step("验证角色状态恢复为正常"):

        assert role_page.wait_for_role_switch_status(
            role_name,
            original_status
        ), "取消状态修改后开关没有恢复"

    # 10. 重新加载角色管理页面
    with allure.step("重新加载角色管理页面"):

        role_page.reload_role_management()

    # 11. 重新查询测试角色
    with allure.step("重新查询测试角色"):

        role_page.search_by_role_name(role_name)

        role_page.wait_for_role_in_table(role_name)

    # 12. 验证重新加载后的状态
    with allure.step("验证角色保存状态没有发生变化"):

        actual_status = (
            role_page.get_role_switch_status(
                role_name
            )
        )

        assert actual_status == original_status, (
            f"取消状态修改后角色状态发生变化，"
            f"原始状态：{original_status}，"
            f"当前状态：{actual_status}"
        )



@allure_case(
    feature="角色管理模块",
    story="角色状态修改",
    title="正常修改角色状态并验证持久化"
)
def test_role_status_switch_success(
        role_page,
        auto_role_data
):

    # 1. 获取唯一测试数据
    role_data = auto_role_data
    role_name = role_data["role_name"]

    # 2. 创建正常状态的测试角色
    with allure.step("创建正常状态的测试角色"):

        message = role_page.add_role(role_data)

        assert message == "新增成功", (
            f"测试角色创建失败：{message}"
        )

        assert role_page.wait_for_add_role_dialog_closed()

    # 3. 查询目标角色
    with allure.step("查询本次创建的测试角色"):

        role_page.search_by_role_name(role_name)

        role_page.wait_for_role_in_table(role_name)

    # 4. 验证角色初始状态
    with allure.step("验证角色初始状态为正常"):

        original_status = (
            role_page.get_role_switch_status(
                role_name
            )
        )

        assert original_status == "true", (
            f"角色初始状态异常：{original_status}"
        )

    # 5. 准备两组状态转换数据
    status_cases = [
        ("停用", "false", "停用成功"),
        ("启用", "true", "启用成功")
    ]

    # 6. 依次执行停用和启用
    for action, expected_status, expected_message in status_cases:

        try:

            # 6.1 点击状态开关
            with allure.step(f"点击状态开关：{action}"):

                role_page.click_role_status_switch(
                    role_name
                )

            # 6.2 验证确认弹窗
            with allure.step(f"验证{action}确认提示"):

                confirm_message = (
                    role_page.get_role_status_confirm_message()
                )

                assert action in confirm_message, (
                    f"确认提示异常：{confirm_message}"
                )

                assert role_name in confirm_message, (
                    f"确认提示中的角色名称错误："
                    f"{confirm_message}"
                )

            # 6.3 确认状态修改
            with allure.step(f"确认{action}角色"):

                message = (
                    role_page.confirm_role_status_change()
                )

            # 6.4 验证操作成功消息
            with allure.step(f"验证{action}成功提示"):

                assert message == expected_message, (
                    f"角色{action}失败，"
                    f"预期：{expected_message}，"
                    f"实际：{message}"
                )

        finally:

            # 如果测试中途失败且确认弹窗仍然打开，
            # 先取消操作，避免影响Fixture清理。
            dialogs = role_page.find_elements(
                role_page.ROLE_STATUS_CONFIRM_DIALOG
            )

            if any(
                dialog.is_displayed()
                for dialog in dialogs
            ):

                role_page.cancel_role_status_change()

        # 6.5 验证当前列表中的开关状态
        with allure.step(f"验证角色{action}后的开关状态"):

            assert role_page.wait_for_role_switch_status(
                role_name,
                expected_status
            )

        # 6.6 重新加载页面
        with allure.step("重新加载角色管理页面"):

            role_page.reload_role_management()

        # 6.7 重新查询目标角色
        with allure.step("重新查询测试角色"):

            role_page.search_by_role_name(role_name)

            role_page.wait_for_role_in_table(role_name)

        # 6.8 获取重新加载后的实际状态
        with allure.step(f"验证{action}结果已持久化"):

            actual_status = (
                role_page.get_role_switch_status(
                    role_name
                )
            )

            assert actual_status == expected_status, (
                f"角色{action}状态未正确保存，"
                f"预期：{expected_status}，"
                f"实际：{actual_status}"
            )

    # 7. 验证角色最终恢复正常
    with allure.step("验证角色最终恢复原始状态"):

        final_status = (
            role_page.get_role_switch_status(
                role_name
            )
        )

        assert final_status == original_status, (
            f"角色最终状态异常：{final_status}"
        )
