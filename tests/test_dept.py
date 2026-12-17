import pytest
import allure
import traceback

from uuid import uuid4
from collections import Counter

from pages.dept_page import DeptPage
from utils.allure_decorators import allure_case
from factories.data_factory import (
    make_valid_dept_data,
    make_dept_family_data
)

pytestmark = [
    pytest.mark.ui,
    pytest.mark.regression
]

def make_missing_dept_keyword():
    """生成极不可能存在的部门查询关键词"""

    return f"zz{uuid4().hex[:12]}"

def make_dept_snapshot(
        records,
        *,
        include_level=False
):
    """生成可用于比较的部门记录快照"""

    fields = [
        "dept_name",
        "order_num",
        "status",
        "create_time"
    ]

    # 如果需要比较展示层级，
    # 则额外加入level字段
    if include_level:

        fields.append("level")

    return Counter(
        tuple(
            record[field]
            for field in fields
        )
        for record in records
    )

def get_dept_descendant_end(
        records,
        parent_index
):
    """计算目标部门后代节点的结束索引（不包含）"""

    # 1. 获取目标父部门层级
    parent_level = records[
        parent_index
    ]["level"]

    # 2. 从父部门的下一条记录开始
    end_index = parent_index + 1

    # 3. 向后遍历所有后代部门
    while end_index < len(records):

        current_level = records[
            end_index
        ]["level"]

        # 4. 遇到同级或更高层级部门，
        # 说明已经离开目标部门子树
        if current_level <= parent_level:

            break

        end_index += 1

    return end_index



def get_normal_ancestor_chain(
        dept_page,
        records,
        dept_name
):
    """获取指定部门及其全部正常上级部门"""

    chain = []

    visited_names = set()

    current_name = dept_name

    while current_name is not None:

        # 防止异常部门结构导致无限循环
        assert current_name not in visited_names, (
            f"部门祖先路径存在异常：{current_name}"
        )

        visited_names.add(current_name)

        context = dept_page.get_dept_context(
            records,
            current_name
        )

        assert context is not None, (
            f"未找到部门：{current_name}"
        )

        record = context["record"]

        assert record["status"] == "正常", (
            f"基础祖先部门处于停用状态：{record}"
        )

        chain.append(record)

        parent = context["parent"]

        current_name = (
            parent["dept_name"]
            if parent is not None
            else None
        )

    return chain

def create_child_by_row(dept_page, dept_data):
    """通过行内新增创建并验证子部门"""

    parent_name = dept_data["parent_dept"]

    # 1. 打开指定父部门的行内新增弹窗
    selected_parent = (
        dept_page.open_add_child_dept_dialog(
            parent_name
        )
    )

    # 2. 验证系统默认上级部门
    assert selected_parent == parent_name, (
        f"行内新增默认上级部门异常："
        f"{selected_parent}"
    )

    # 3. 填写表单，保留默认上级部门
    dept_page.fill_add_dept_form(
        **dept_data,
        keep_parent=True
    )

    # 4. 验证完整表单数据
    actual_values = (
        dept_page.get_add_dept_form_values()
    )

    assert actual_values == dept_data, (
        f"行内新增表单数据异常：{actual_values}"
    )

    # 5. 提交新增
    message = dept_page.submit_add_dept()

    assert message == "新增成功", (
        f"行内新增子部门失败：{message}"
    )

    assert dept_page.wait_for_add_dept_dialog_closed()

    # 6. 验证持久化及父子关系
    context, records = assert_dept_persisted(
        dept_page,
        dept_data
    )

    return context

def create_dept_family(
        dept_page,
        parent_data,
        child_data,
        grandchild_data
):
    """依次创建三级测试部门"""

    with allure.step("通过顶部新增创建临时父部门"):

        create_and_verify_dept(
            dept_page,
            parent_data
        )

    with allure.step("通过行内新增创建临时子部门"):

        create_child_by_row(
            dept_page,
            child_data
        )

    with allure.step("通过行内新增创建临时孙部门"):

        create_child_by_row(
            dept_page,
            grandchild_data
        )

def assert_family_records(
        dept_page,
        before_records,
        expected_family,
        *,
        level_delta=0
):
    """验证多级测试部门的数据及树形关系"""

    # 1. 刷新完整部门树
    after_records = (
        dept_page.load_full_dept_records()
    )

    # 2. 整体记录总数不应变化
    assert len(after_records) == len(before_records), (
        "部门综合操作后记录总数发生变化"
    )

    family_names = [
        data["dept_name"]
        for data in expected_family
    ]

    # 3. 分别验证每个测试部门
    for expected_data in expected_family:

        dept_name = expected_data["dept_name"]

        old_context = dept_page.get_dept_context(
            before_records,
            dept_name
        )

        new_context = dept_page.get_dept_context(
            after_records,
            dept_name
        )

        assert old_context is not None

        assert new_context is not None, (
            f"目标部门不存在：{dept_name}"
        )

        # 4. 计算预期部门列表记录
        expected_record = {
            **old_context["record"],

            "status": expected_data["status"],

            "level": (
                old_context["record"]["level"]
                + level_delta
            )
        }

        actual_record = new_context["record"]

        # 5. 验证全部列表字段
        assert actual_record == expected_record, (
            f"部门记录异常：{dept_name}，"
            f"预期：{expected_record}，"
            f"实际：{actual_record}"
        )

        # 6. 验证直接父部门
        actual_parent = new_context["parent"]

        assert actual_parent is not None

        assert actual_parent["dept_name"] == (
            expected_data["parent_dept"]
        ), f"部门直接父节点异常：{dept_name}"

        # 7. 验证父子层级关系
        assert actual_record["level"] == (
            actual_parent["level"] + 1
        ), f"部门父子层级异常：{dept_name}"

        # 8. 验证节点是否具有子部门
        assert new_context["has_children"] == (
            old_context["has_children"]
        ), f"部门子节点关系发生异常：{dept_name}"

    # 9. 验证非目标部门的数据保持不变
    assert_other_depts_unchanged(
        before_records,
        after_records,
        *family_names
    )

    return after_records

def assert_family_details(
        dept_page,
        expected_family
):
    """验证多级部门的完整持久化字段"""

    dept_page.load_full_dept_records()

    for expected_data in expected_family:

        dept_name = expected_data["dept_name"]

        with allure.step(
            f"验证部门完整详情：{dept_name}"
        ):

            dept_page.open_edit_dept_dialog(
                dept_name
            )

            try:

                actual_values = (
                    dept_page.get_edit_dept_form_values()
                )

                assert actual_values == expected_data, (
                    f"部门完整数据异常：{dept_name}，"
                    f"预期：{expected_data}，"
                    f"实际：{actual_values}"
                )

            finally:

                dept_page.cancel_edit_dept()

def submit_dept_status_change(
        dept_page,
        current_data,
        new_status,
        *,
        expected_message="修改成功"
):
    """修改指定测试部门状态并验证提交结果"""

    dept_name = current_data["dept_name"]

    # 1. 打开目标部门修改弹窗
    dept_page.open_edit_dept_dialog(
        dept_name
    )

    # 2. 验证修改前完整表单
    actual_values = (
        dept_page.get_edit_dept_form_values()
    )

    assert actual_values == current_data, (
        f"状态修改前部门数据异常：{actual_values}"
    )

    # 3. 仅修改部门状态
    dept_page.select_add_dept_status(
        new_status,
        editing=True
    )

    # 4. 计算修改后的预期表单
    expected_values = {
        **current_data,
        "status": new_status
    }

    assert (
        dept_page.get_edit_dept_form_values()
        == expected_values
    ), "切换部门状态影响了其他表单字段"

    # 5. 提交修改
    message = dept_page.submit_edit_dept()

    assert message == expected_message, (
        f"部门状态修改结果异常：{dept_name}，"
        f"预期：{expected_message}，"
        f"实际：{message}"
    )

    # 6. 根据预期业务结果处理弹窗
    if expected_message == "修改成功":

        assert (
            dept_page.wait_for_edit_dept_dialog_closed()
        )

    else:

        # 业务异常后弹窗应保持打开
        assert dept_page.is_visible(
            dept_page.EDIT_DEPT_DIALOG
        )

        assert dept_page.cancel_edit_dept()

    return message

@pytest.fixture(scope="function")
def auto_dept_data(dept_page):
    """提供唯一部门测试数据，并在测试结束后安全清理"""

    # ==========================
    # Setup：准备测试数据
    # ==========================

    dept_data = make_valid_dept_data()

    dept_name = dept_data["dept_name"]

    parent_name = dept_data["parent_dept"]

    print(f"\n准备测试部门：{dept_name}")
    print(f"上级部门：{parent_name}")

    # 1. 获取完整部门树
    records = dept_page.load_full_dept_records()

    # 2. 确认测试部门执行前不存在
    assert dept_page.get_dept_context(
        records,
        dept_name
    ) is None, (
        f"测试部门名称已存在：{dept_name}"
    )

    # 3. 确认上级部门存在且唯一
    parent_context = dept_page.get_dept_context(
        records,
        parent_name
    )

    assert parent_context is not None, (
        f"上级部门不存在：{parent_name}"
    )

    # 4. 确认上级部门状态正常
    assert (
        parent_context["record"]["status"]
        == "正常"
    ), f"上级部门不是正常状态：{parent_name}"

    # 5. 保存独立清理数据
    cleanup_data = dept_data.copy()

    try:

        # 将测试数据交给测试函数
        yield dept_data

    finally:

        # ==========================
        # Teardown：自动清理
        # ==========================

        print(f"\n开始清理测试部门：{dept_name}")

        with allure.step("安全清理本次测试部门"):

            deleted = dept_page.delete_test_dept(
                cleanup_data
            )

            if deleted:

                print(
                    f"测试部门清理成功：{dept_name}"
                )

            else:

                print(
                    f"当前未查询到测试部门：{dept_name}"
                )

@pytest.fixture(scope="function")
def dept_validation_scope(dept_page):
    """注册本次测试数据，并在结束后逆序清理"""

    # ==========================
    # Setup：保存执行前的完整数据
    # ==========================

    baseline_records = (
        dept_page.load_full_dept_records()
    )

    baseline_snapshot = make_dept_snapshot(
        baseline_records,
        include_level=True
    )

    baseline_names = {
        record["dept_name"]
        for record in baseline_records
    }

    # 保存所有待清理测试数据
    registered_data = []

    def register(dept_data):
        """在实际提交之前注册测试数据"""

        dept_name = dept_data["dept_name"]
        parent_name = dept_data["parent_dept"]

        # 1. 测试数据安全检查
        assert dept_name.startswith("auto_dept_")

        assert dept_data["leader"].startswith("auto_")

        # 2. 本次测试名称执行前必须不存在
        assert dept_name not in baseline_names, (
            f"测试部门名称执行前已存在：{dept_name}"
        )

        # 3. 同一个父部门作用域不能重复注册
        assert not any(
            item["dept_name"] == dept_name
            and item["parent_dept"] == parent_name
            for item in registered_data
        ), "相同部门作用域重复注册"

        # 4. 保存独立的清理数据
        registered_data.append(
            dept_data.copy()
        )

        print(f"\n注册测试部门：{dept_data}")

        return dept_data

    context = {
        "register": register,
        "baseline_records": baseline_records,
        "baseline_snapshot": baseline_snapshot
    }

    try:

        yield context

    finally:

        # ==========================
        # Teardown：逆序清理
        # ==========================

        cleanup_errors = []

        name_counts = Counter(
            item["dept_name"]
            for item in registered_data
        )

        for dept_data in reversed(registered_data):

            try:

                dept_name = dept_data["dept_name"]

                deleted = dept_page.delete_test_dept(
                    dept_data,
                    allow_same_name=(
                        name_counts[dept_name] > 1
                    )
                )

                if deleted:

                    print(
                        f"\n测试部门清理成功："
                        f"{dept_data['parent_dept']}/"
                        f"{dept_name}"
                    )

                else:

                    print(
                        f"\n目标作用域内未发现测试部门："
                        f"{dept_data['parent_dept']}/"
                        f"{dept_name}"
                    )


            except Exception as exc:

                # 1. 获取完整异常调用栈

                error_traceback = traceback.format_exc()

                # 2. 记录清理失败的部门身份

                error_message = (

                    f"\n测试部门清理异常\n"

                    f"部门名称：{dept_data['dept_name']}\n"

                    f"上级部门：{dept_data['parent_dept']}\n"

                    f"异常类型：{type(exc).__name__}\n"

                    f"异常信息：{exc}\n"

                    f"完整异常调用栈：\n"

                    f"{error_traceback}"

                )

                # 3. 输出完整异常信息

                print(error_message)

                # 4. 收集清理异常

                cleanup_errors.append(

                    error_message

                )

                # 5. 保存Allure异常信息及现场截图

                try:

                    allure.attach(

                        error_message,

                        name=(

                            f"部门清理异常-"

                            f"{dept_data['dept_name']}"

                        ),

                        attachment_type=(

                            allure.attachment_type.TEXT

                        )

                    )

                    allure.attach(

                        dept_page.driver.get_screenshot_as_png(),

                        name=(

                            f"清理失败现场-"

                            f"{dept_data['parent_dept']}"

                        ),

                        attachment_type=(

                            allure.attachment_type.PNG

                        )

                    )

                    allure.attach(

                        dept_page.driver.current_url,

                        name="清理异常时的页面URL",

                        attachment_type=(

                            allure.attachment_type.TEXT

                        )

                    )


                except Exception as diagnostic_exc:

                    print(

                        f"保存清理异常诊断信息失败："

                        f"{diagnostic_exc!r}"

                    )

        # 5. 最终检查完整部门数据是否恢复
        try:

            current_records = (
                dept_page.load_full_dept_records()
            )

            current_snapshot = make_dept_snapshot(
                current_records,
                include_level=True
            )

            if current_snapshot != baseline_snapshot:

                added = (
                    current_snapshot - baseline_snapshot
                )

                removed = (
                    baseline_snapshot - current_snapshot
                )

                cleanup_errors.append(
                    f"测试结束后部门列表未恢复，"
                    f"新增或变化：{added}，"
                    f"缺失或变化：{removed}"
                )

        except Exception as exc:

            cleanup_errors.append(
                f"最终部门列表检查失败：{exc!r}"
            )

        # 6. 统一报告清理异常
        assert not cleanup_errors, (
            f"部门异常测试数据清理失败："
            f"{cleanup_errors}"
        )

def create_and_verify_dept(dept_page, dept_data):
    """创建测试部门，并验证保存结果"""

    message = dept_page.add_dept(
        dept_data
    )

    assert message == "新增成功", (
        f"测试部门创建失败：{message}"
    )

    assert dept_page.wait_for_add_dept_dialog_closed()

    # 重新加载完整部门树
    records = dept_page.load_full_dept_records()

    context = dept_page.get_scoped_dept_context(
        records,
        dept_data["dept_name"],
        dept_data["parent_dept"]
    )

    assert context is not None, (
        f"未查询到新增部门：{dept_data}"
    )

    # 验证列表数据
    actual_record = context["record"]

    assert (
        actual_record["order_num"]
        == dept_data["order_num"]
    )

    assert (
        actual_record["status"]
        == dept_data["status"]
    )

    assert context["has_children"] is False

    # 验证完整字段持久化
    dept_page.open_edit_dept_dialog(
        dept_data["dept_name"],
        parent_name=dept_data["parent_dept"]
    )

    actual_values = (
        dept_page.get_edit_dept_form_values()
    )

    assert actual_values == dept_data, (
        f"新增部门持久化数据异常：{actual_values}"
    )

    assert dept_page.cancel_edit_dept()

    return context

def assert_dept_persisted(
        dept_page,
        expected_data
):
    """重新加载部门并验证完整持久化数据"""

    dept_name = expected_data["dept_name"]

    parent_name = expected_data["parent_dept"]

    # 1. 刷新并获取完整部门树
    records = dept_page.load_full_dept_records()

    # 2. 精确查找名称唯一的测试部门
    context = dept_page.get_dept_context(
        records,
        dept_name
    )

    assert context is not None, (
        f"未找到目标部门：{dept_name}"
    )

    record = context["record"]

    parent = context["parent"]

    # 3. 验证列表业务数据
    assert record["dept_name"] == dept_name

    assert (
        record["order_num"]
        == expected_data["order_num"]
    ), f"部门排序异常：{record}"

    assert (
        record["status"]
        == expected_data["status"]
    ), f"部门状态异常：{record}"

    assert record["create_time"]

    # 4. 验证直接父部门及层级
    assert parent is not None

    assert parent["dept_name"] == parent_name, (
        f"部门上级关系异常：{context}"
    )

    assert (
        record["level"]
        == parent["level"] + 1
    )

    assert context["has_children"] is False

    # 5. 打开修改弹窗读取完整保存数据
    dept_page.open_edit_dept_dialog(
        dept_name
    )

    try:

        actual_values = (
            dept_page.get_edit_dept_form_values()
        )

        assert actual_values == expected_data, (
            f"部门持久化数据异常，"
            f"预期：{expected_data}，"
            f"实际：{actual_values}"
        )

    finally:

        dept_page.cancel_edit_dept()

    # 6. 返回部门上下文及完整树记录
    return context, records

def assert_other_depts_unchanged(
        before_records,
        after_records,
        *excluded_names
):
    """验证非目标部门的数据保持不变"""

    excluded_names = set(excluded_names)

    # 1. 排除修改前的目标部门
    before_others = [
        record
        for record in before_records
        if record["dept_name"] not in excluded_names
    ]

    # 2. 排除修改后的目标部门
    after_others = [
        record
        for record in after_records
        if record["dept_name"] not in excluded_names
    ]

    # 3. 生成非目标部门数据快照
    before_snapshot = make_dept_snapshot(
        before_others,
        include_level=True
    )

    after_snapshot = make_dept_snapshot(
        after_others,
        include_level=True
    )

    # 4. 验证其他部门未发生变化
    assert before_snapshot == after_snapshot, (
        f"修改部门影响了其他部门数据，"
        f"新增或变化："
        f"{after_snapshot - before_snapshot}，"
        f"缺失或变化："
        f"{before_snapshot - after_snapshot}"
    )


@allure_case(
    feature="部门管理模块",
    story="部门页面",
    title="验证部门管理页面正常打开"
)
def test_open_dept_management(dept_page):

    with allure.step("验证部门管理页面正常显示"):

        assert dept_page.is_dept_management_page(), (
            "部门管理页面未正常打开，"
            "查询区域、操作区域或表格元素未显示"
        )

@allure_case(
    feature="部门管理模块",
    story="部门列表",
    title="验证部门表格数据正常加载"
)
def test_dept_table_data_loaded(dept_page):

    # 1. 等待部门列表加载
    with allure.step("等待部门表格数据加载"):

        records = (
            dept_page.wait_for_dept_records()
        )

    # 2. 验证部门列表存在数据
    with allure.step("验证部门列表非空"):

        assert records, "部门列表没有数据"

    # 3. 输出当前部门数据
    with allure.step("输出当前部门列表数据"):

        print(f"\n当前可见部门数量：{len(records)}")

        for record in records:

            print(record)

@allure_case(
    feature="部门管理模块",
    story="部门列表",
    title="验证部门表格字段读取正确"
)
def test_read_dept_records(dept_page):

    # 1. 获取部门列表数据
    with allure.step("获取当前部门列表数据"):

        records = (
            dept_page.wait_for_dept_records()
        )

    # 2. 定义预期字段
    expected_fields = {
        "dept_name",
        "order_num",
        "status",
        "create_time",
        "level"
    }

    # 3. 逐条验证部门记录
    with allure.step("验证部门记录字段及数据格式"):

        for record in records:

            # 验证字段完整性
            assert set(record.keys()) == expected_fields, (
                f"部门记录字段异常：{record}"
            )

            # 验证部门名称
            assert record["dept_name"], (
                f"部门名称为空：{record}"
            )

            # 验证排序为整数形式
            assert record["order_num"].lstrip("-").isdigit(), (
                f"部门排序格式异常：{record}"
            )

            # 验证状态值
            assert record["status"] in (
                "正常",
                "停用"
            ), f"部门状态异常：{record}"

            # 验证创建时间
            assert record["create_time"], (
                f"部门创建时间为空：{record}"
            )

            # 验证部门层级
            assert isinstance(
                record["level"],
                int
            ), f"部门层级类型异常：{record}"

            assert record["level"] >= 0, (
                f"部门层级值异常：{record}"
            )

@allure_case(
    feature="部门管理模块",
    story="部门树形表格",
    title="验证部门树形展示层级正确"
)
def test_dept_tree_levels(dept_page):

    # 1. 获取初始可见部门数据
    with allure.step("获取部门树形表格数据"):

        records = (
            dept_page.wait_for_dept_records()
        )

    # 2. 提取部门层级
    with allure.step("获取所有可见部门层级"):

        levels = [
            record["level"]
            for record in records
        ]

        print(f"\n部门层级列表：{levels}")

    # 3. 验证首条记录为根层部门
    with allure.step("验证根层部门存在"):

        assert levels[0] == 0, (
            f"首条部门层级异常：{records[0]}"
        )

    # 4. 验证存在子部门
    with allure.step("验证部门树包含可见子部门"):

        assert any(
            level > 0
            for level in levels
        ), "未读取到可见子部门，请检查初始展开状态"

    # 5. 验证相邻部门之间的层级变化
    with allure.step("验证部门层级没有异常跨级"):

        for index in range(1, len(records)):

            previous = records[index - 1]

            current = records[index]

            assert (
                current["level"]
                <= previous["level"] + 1
            ), (
                f"部门层级发生异常跨级，"
                f"上一部门：{previous}，"
                f"当前部门：{current}"
            )

@allure_case(
    feature="部门管理模块",
    story="部门查询",
    title="根据部门名称查询已存在的部门"
)
def test_search_existing_dept(dept_page):

    # 1. 获取初始部门列表
    with allure.step("获取初始部门列表"):

        baseline_records = (
            dept_page.wait_for_dept_records()
        )

    # 2. 准备查询条件
    keyword = "研发部门"

    # 3. 根据初始数据计算预期结果
    with allure.step("计算预期部门查询结果"):

        expected_records = [
            record
            for record in baseline_records
            if keyword.casefold()
            in record["dept_name"].casefold()
        ]

        assert any(
            record["dept_name"] == keyword
            for record in expected_records
        ), f"初始部门列表不存在：{keyword}"

    # 4. 建立无数据查询基准
    with allure.step("查询不存在的部门"):

        dept_page.search_depts(
            dept_name=make_missing_dept_keyword()
        )

        assert dept_page.wait_for_empty_result()

    # 5. 执行目标部门查询
    with allure.step(f"查询部门名称：{keyword}"):

        dept_page.search_depts(
            dept_name=keyword
        )

        actual_records = (
            dept_page.wait_for_dept_records()
        )

    # 6. 验证查询结果
    with allure.step("验证部门查询结果正确"):

        actual_names = [
            record["dept_name"]
            for record in actual_records
        ]

        assert keyword in actual_names, (
            f"未查询到目标部门：{keyword}"
        )

        assert all(
            keyword.casefold() in name.casefold()
            for name in actual_names
        ), f"存在不符合查询条件的部门：{actual_names}"

        # 比较业务数据，不比较展示层级
        assert (
            make_dept_snapshot(actual_records)
            == make_dept_snapshot(expected_records)
        ), (
            f"部门查询结果异常，"
            f"预期：{expected_records}，"
            f"实际：{actual_records}"
        )

        print(f"\n部门查询结果：{actual_records}")

@allure_case(
    feature="部门管理模块",
    story="部门查询",
    title="根据部分部门名称进行模糊查询"
)
def test_search_fuzzy_dept(dept_page):

    # 1. 获取初始部门数据
    with allure.step("获取初始部门列表"):

        baseline_records = (
            dept_page.wait_for_dept_records()
        )

    # 2. 准备模糊查询关键词
    keyword = "部门"

    # 3. 计算预期查询结果
    with allure.step("计算模糊查询预期结果"):

        expected_records = [
            record
            for record in baseline_records
            if keyword in record["dept_name"]
        ]

        assert expected_records, (
            f"初始列表没有符合关键词的部门：{keyword}"
        )

        # 确认至少存在部分匹配记录
        assert any(
            record["dept_name"] != keyword
            for record in expected_records
        ), "当前数据无法有效验证模糊查询"

    # 4. 建立无数据基准
    with allure.step("建立无数据查询基准"):

        dept_page.search_depts(
            dept_name=make_missing_dept_keyword()
        )

        assert dept_page.wait_for_empty_result()

    # 5. 执行模糊查询
    with allure.step(f"模糊查询部门：{keyword}"):

        dept_page.search_depts(
            dept_name=keyword
        )

        actual_records = (
            dept_page.wait_for_dept_records()
        )

    # 6. 验证全部部门符合查询条件
    with allure.step("验证部门名称匹配查询关键词"):

        assert all(
            keyword in record["dept_name"]
            for record in actual_records
        ), f"存在不符合查询条件的部门：{actual_records}"

    # 7. 验证查询结果完整性
    with allure.step("验证模糊查询结果完整"):

        assert (
            make_dept_snapshot(actual_records)
            == make_dept_snapshot(expected_records)
        ), (
            f"模糊查询结果不一致，"
            f"预期：{expected_records}，"
            f"实际：{actual_records}"
        )

        print(f"\n预期部门数量：{len(expected_records)}")
        print(f"实际部门数量：{len(actual_records)}")

@allure_case(
    feature="部门管理模块",
    story="部门查询",
    title="查询不存在的部门"
)
def test_search_nonexistent_dept(dept_page):

    # 1. 确认初始列表存在数据
    with allure.step("确认部门初始列表非空"):

        baseline_records = (
            dept_page.wait_for_dept_records()
        )

        assert baseline_records

    # 2. 生成不存在的部门关键词
    keyword = make_missing_dept_keyword()

    # 3. 执行部门查询
    with allure.step(f"查询不存在的部门：{keyword}"):

        dept_page.search_depts(
            dept_name=keyword
        )

    # 4. 等待无数据状态
    with allure.step("验证部门列表显示无数据"):

        assert dept_page.wait_for_empty_result(), (
            "查询不存在的部门后仍然存在数据"
        )

    # 5. 验证查询条件
    with allure.step("验证查询条件正确填写"):

        actual_values = (
            dept_page.get_search_form_values()
        )

        assert actual_values == {
            "dept_name": keyword,
            "status": ""
        }, f"部门查询条件异常：{actual_values}"

@allure_case(
    feature="部门管理模块",
    story="部门查询",
    title="根据部门状态进行正反向筛选"
)
def test_filter_dept_by_status(dept_page):

    # 1. 获取初始部门列表
    with allure.step("获取初始部门数据"):

        baseline_records = (
            dept_page.wait_for_dept_records()
        )

    # 2. 动态查找适合状态筛选的正常部门
    with allure.step("查找正常状态的目标部门"):

        target_dept = next(
            (
                record
                for record in baseline_records
                if record["status"] == "正常"
                and all(
                    candidate["status"] == "正常"
                    for candidate in baseline_records
                    if record["dept_name"].casefold()
                    in candidate["dept_name"].casefold()
                )
            ),
            None
        )

        assert target_dept is not None, (
            "当前列表不存在适合正反向筛选的正常部门"
        )

        dept_name = target_dept["dept_name"]

        expected_records = [
            record
            for record in baseline_records
            if dept_name.casefold()
            in record["dept_name"].casefold()
        ]

        print(f"\n目标部门：{dept_name}")

    # 3. 建立无数据查询基准
    with allure.step("建立无数据查询基准"):

        dept_page.search_depts(
            dept_name=make_missing_dept_keyword()
        )

        assert dept_page.wait_for_empty_result()

    # 4. 不限制状态，查询目标部门
    with allure.step("确认目标部门存在"):

        dept_page.search_depts(
            dept_name=dept_name
        )

        records = (
            dept_page.wait_for_dept_records()
        )

        assert (
            make_dept_snapshot(records)
            == make_dept_snapshot(expected_records)
        ), "目标部门查询结果异常"

        assert all(
            record["status"] == "正常"
            for record in records
        )

    # 5. 反向筛选
    with allure.step("使用停用状态筛选正常部门"):

        dept_page.search_depts(
            dept_name=dept_name,
            status="停用"
        )

        actual_values = (
            dept_page.get_search_form_values()
        )

        assert actual_values == {
            "dept_name": dept_name,
            "status": "停用"
        }

        assert dept_page.wait_for_empty_result(), (
            "正常部门不应出现在停用状态查询结果中"
        )

    # 6. 正向筛选
    with allure.step("使用正常状态重新查询部门"):

        dept_page.search_depts(
            dept_name=dept_name,
            status="正常"
        )

        actual_values = (
            dept_page.get_search_form_values()
        )

        assert actual_values == {
            "dept_name": dept_name,
            "status": "正常"
        }

        actual_records = (
            dept_page.wait_for_dept_records()
        )

    # 7. 验证正向筛选结果
    with allure.step("验证正常状态筛选结果"):

        assert all(
            record["status"] == "正常"
            for record in actual_records
        ), f"部门状态筛选异常：{actual_records}"

        assert (
            make_dept_snapshot(actual_records)
            == make_dept_snapshot(expected_records)
        ), (
            f"部门状态筛选结果异常，"
            f"预期：{expected_records}，"
            f"实际：{actual_records}"
        )

@allure_case(
    feature="部门管理模块",
    story="部门查询",
    title="重置部门查询条件并恢复部门树"
)
def test_reset_dept_search(dept_page):

    # 1. 保存初始部门列表
    with allure.step("保存初始部门列表"):

        original_records = (
            dept_page.wait_for_dept_records()
        )

        original_snapshot = make_dept_snapshot(
            original_records,
            include_level=True
        )

    # 2. 准备不存在的部门关键词
    keyword = make_missing_dept_keyword()

    # 3. 同时设置名称和状态查询条件
    with allure.step("设置部门名称和状态查询条件"):

        dept_page.search_depts(
            dept_name=keyword,
            status="正常"
        )

        assert dept_page.wait_for_empty_result()

    # 4. 确认查询条件已经填写
    with allure.step("验证当前部门查询条件"):

        actual_values = (
            dept_page.get_search_form_values()
        )

        assert actual_values == {
            "dept_name": keyword,
            "status": "正常"
        }, f"查询条件填写异常：{actual_values}"

    # 5. 点击重置
    with allure.step("重置部门查询条件"):

        dept_page.reset_search()

        current_records = (
            dept_page.wait_for_dept_records()
        )

    # 6. 验证查询条件已清空
    with allure.step("验证查询条件全部清空"):

        actual_values = (
            dept_page.get_search_form_values()
        )

        expected_values = {
            "dept_name": "",
            "status": ""
        }

        assert actual_values == expected_values, (
            f"部门查询条件未正确清空：{actual_values}"
        )

    # 7. 验证部门数据和展示层级恢复
    with allure.step("验证部门树恢复正常"):

        current_snapshot = make_dept_snapshot(
            current_records,
            include_level=True
        )

        assert current_snapshot == original_snapshot, (
            f"部门树恢复异常，"
            f"原始数据：{original_records}，"
            f"当前数据：{current_records}"
        )

        print(f"\n原始部门数量：{len(original_records)}")
        print(f"重置部门数量：{len(current_records)}")

@allure_case(
    feature="部门管理模块",
    story="部门树形表格",
    title="验证部门树全局展开与折叠"
)
def test_expand_collapse_all_depts(dept_page):

    # 1. 获取初始部门数据
    with allure.step("获取初始全部部门数据"):

        original_records = (
            dept_page.wait_for_dept_records()
        )

        original_counts = (
            dept_page.get_dept_row_counts()
        )

        original_names = [
            record["dept_name"]
            for record in original_records
        ]

        # 确认初始部门树全部展开
        assert original_counts["hidden"] == 0, (
            f"初始部门树未全部展开："
            f"{original_counts}"
        )

        assert (
            original_counts["total"]
            == len(original_records)
        )

        print(
            f"\n初始部门数量："
            f"{original_counts}"
        )

    # 2. 计算全局折叠后的预期结果
    with allure.step("计算折叠后的预期部门数据"):

        expected_records = [
            record
            for record in original_records
            if record["level"] == 0
        ]

        expected_names = [
            record["dept_name"]
            for record in expected_records
        ]

        assert expected_records, (
            "初始部门列表不存在根层部门"
        )

        assert (
            len(expected_records)
            < len(original_records)
        ), "初始列表没有子部门，无法验证折叠功能"

    # 3. 执行全局折叠
    with allure.step("点击全局展开折叠按钮"):

        dept_page.click_expand_collapse_all()

        collapsed_records = (
            dept_page.wait_for_visible_dept_records(
                expected_names
            )
        )

    # 4. 验证折叠后的部门数据
    with allure.step("验证折叠后仅显示根层部门"):

        assert collapsed_records == expected_records, (
            f"全局折叠后的部门数据异常："
            f"{collapsed_records}"
        )

        assert all(
            record["level"] == 0
            for record in collapsed_records
        )

    # 5. 验证DOM数据行与可见数据行数量
    with allure.step("验证子部门隐藏但未被移除"):

        collapsed_counts = (
            dept_page.get_dept_row_counts()
        )

        assert collapsed_counts["total"] == (
            original_counts["total"]
        ), "折叠后DOM数据行总数发生变化"

        assert collapsed_counts["visible"] == (
            len(expected_records)
        ), "折叠后可见部门数量异常"

        assert collapsed_counts["hidden"] == (
            len(original_records)
            - len(expected_records)
        ), "折叠后隐藏部门数量异常"

        print(
            f"\n折叠后部门数量："
            f"{collapsed_counts}"
        )

    # 6. 再次点击全局展开折叠按钮
    with allure.step("重新展开全部部门"):

        dept_page.click_expand_collapse_all()

        expanded_records = (
            dept_page.wait_for_visible_dept_records(
                original_names
            )
        )

    # 7. 验证全部部门数据恢复
    with allure.step("验证完整部门树恢复"):

        assert expanded_records == original_records, (
            f"重新展开后的部门数据异常，"
            f"原始数据：{original_records}，"
            f"当前数据：{expanded_records}"
        )

        expanded_counts = (
            dept_page.get_dept_row_counts()
        )

        assert expanded_counts == original_counts, (
            f"部门数据行数量恢复异常："
            f"{expanded_counts}"
        )

        print(
            f"\n重新展开后部门数量："
            f"{expanded_counts}"
        )

@allure_case(
    feature="部门管理模块",
    story="部门树形表格",
    title="验证指定部门展开折叠及数据隔离"
)
def test_expand_collapse_single_dept(dept_page):

    # 1. 获取初始部门列表
    with allure.step("获取初始部门树数据"):

        original_records = (
            dept_page.wait_for_dept_records()
        )

        original_counts = (
            dept_page.get_dept_row_counts()
        )

        assert original_counts["hidden"] == 0, (
            "初始部门树未全部展开"
        )

        assert (
            original_counts["total"]
            == len(original_records)
        )

        original_names = [
            record["dept_name"]
            for record in original_records
        ]

        # 统计部门名称出现次数
        name_counts = Counter(
            original_names
        )

    # 2. 动态选择具有子部门的非根部门
    with allure.step("选择适合局部折叠的父部门"):

        target_index = next(
            (
                index
                for index in range(
                    len(original_records) - 1
                )
                if original_records[index]["level"] > 0
                and (
                    original_records[index + 1]["level"]
                    > original_records[index]["level"]
                )
                and name_counts[
                    original_records[index]["dept_name"]
                ] == 1
            ),
            None
        )

        assert target_index is not None, (
            "未找到名称唯一且具有子部门的非根部门"
        )

        target_record = original_records[
            target_index
        ]

        dept_name = target_record["dept_name"]

        print(f"\n目标部门：{dept_name}")

    # 3. 计算目标部门的后代节点
    with allure.step("计算目标部门全部后代节点"):

        end_index = get_dept_descendant_end(
            original_records,
            target_index
        )

        descendants = original_records[
            target_index + 1:end_index
        ]

        assert descendants, (
            f"目标部门不存在后代：{dept_name}"
        )

        descendant_names = [
            record["dept_name"]
            for record in descendants
        ]

        print(
            f"\n目标部门全部后代："
            f"{descendant_names}"
        )

    # 4. 计算局部折叠后应保留的数据
    with allure.step("计算局部折叠后的预期数据"):

        expected_records = (
            original_records[:target_index + 1]
            + original_records[end_index:]
        )

        expected_names = [
            record["dept_name"]
            for record in expected_records
        ]

        assert dept_name in expected_names

    # 5. 验证目标部门初始展开状态
    with allure.step("验证目标部门初始展开"):

        assert dept_page.is_dept_expanded(
            dept_name
        ) is True

    # 6. 折叠目标部门
    with allure.step(f"折叠目标部门：{dept_name}"):

        actual_state = (
            dept_page.set_dept_expanded(
                dept_name,
                False
            )
        )

        assert actual_state is False

        collapsed_records = (
            dept_page.wait_for_visible_dept_records(
                expected_names
            )
        )

    # 7. 验证局部折叠数据隔离
    with allure.step("验证仅目标部门的后代被隐藏"):

        assert collapsed_records == expected_records, (
            f"局部折叠影响了非目标部门数据，"
            f"预期：{expected_records}，"
            f"实际：{collapsed_records}"
        )

        collapsed_counts = (
            dept_page.get_dept_row_counts()
        )

        assert collapsed_counts["total"] == (
            original_counts["total"]
        )

        assert collapsed_counts["hidden"] == (
            len(descendants)
        )

        assert collapsed_counts["visible"] == (
            len(expected_records)
        )

        print(
            f"\n局部折叠后数据行数量："
            f"{collapsed_counts}"
        )

    # 8. 重复设置折叠状态，验证幂等性
    with allure.step("重复设置折叠状态"):

        assert dept_page.set_dept_expanded(
            dept_name,
            False
        ) is False

        repeated_records = (
            dept_page.wait_for_visible_dept_records(
                expected_names
            )
        )

        assert repeated_records == collapsed_records, (
            "重复设置折叠状态后部门数据异常"
        )

    # 9. 重新展开目标部门
    with allure.step(f"重新展开目标部门：{dept_name}"):

        assert dept_page.set_dept_expanded(
            dept_name,
            True
        ) is True

        expanded_records = (
            dept_page.wait_for_visible_dept_records(
                original_names
            )
        )

        assert expanded_records == original_records, (
            "重新展开目标部门后，原始数据未完整恢复"
        )

        assert (
            dept_page.get_dept_row_counts()
            == original_counts
        )

    # 10. 重复设置展开状态，验证幂等性
    with allure.step("重复设置展开状态"):

        assert dept_page.set_dept_expanded(
            dept_name,
            True
        ) is True

        final_records = (
            dept_page.wait_for_visible_dept_records(
                original_names
            )
        )

        assert final_records == original_records, (
            "重复设置展开状态后部门数据异常"
        )

@allure_case(
    feature="部门管理模块",
    story="新增部门",
    title="验证新增部门弹窗正常打开"
)
def test_open_add_dept_dialog(dept_page):

    # 1. 打开新增部门弹窗
    with allure.step("打开新增部门弹窗"):

        dept_page.open_add_dept_dialog()

    # 2. 验证弹窗标题
    with allure.step("验证新增部门弹窗标题"):

        actual_title = (
            dept_page.get_add_dept_dialog_title()
        )

        assert actual_title == "添加部门", (
            f"新增部门弹窗标题异常：{actual_title}"
        )

    # 3. 验证表单元素完整性
    with allure.step("验证新增部门表单元素"):

        required_elements = {

            "上级部门":
                dept_page.ADD_PARENT_DEPT_SELECT,

            "部门名称":
                dept_page.ADD_DEPT_NAME_INPUT,

            "显示排序":
                dept_page.ADD_DEPT_ORDER_INPUT,

            "负责人":
                dept_page.ADD_DEPT_LEADER_INPUT,

            "联系电话":
                dept_page.ADD_DEPT_PHONE_INPUT,

            "邮箱":
                dept_page.ADD_DEPT_EMAIL_INPUT,

            "部门状态":
                dept_page.ADD_DEPT_STATUS_GROUP,

            "确定按钮":
                dept_page.ADD_DEPT_SUBMIT_BUTTON,

            "取消按钮":
                dept_page.ADD_DEPT_CANCEL_BUTTON
        }

        for field, locator in required_elements.items():

            assert dept_page.is_visible(locator), (
                f"新增部门表单元素未显示：{field}"
            )

    # 4. 验证默认部门状态
    with allure.step("验证部门默认状态为正常"):

        actual_status = (
            dept_page.get_selected_dept_status()
        )

        assert actual_status == "正常", (
            f"部门默认状态异常：{actual_status}"
        )

    # 5. 取消新增部门
    with allure.step("取消新增部门并验证弹窗关闭"):

        assert dept_page.cancel_add_dept(), (
            "新增部门弹窗未正常关闭"
        )

@allure_case(
    feature="部门管理模块",
    story="新增部门",
    title="验证上级部门选择与切换"
)
def test_select_parent_dept(dept_page):

    # 1. 获取初始部门数据
    with allure.step("获取初始部门树数据"):

        records = (
            dept_page.wait_for_dept_records()
        )

        row_counts = dept_page.get_dept_row_counts()

        assert row_counts["hidden"] == 0, (
            "初始部门树未全部展开"
        )

        name_counts = Counter(
            record["dept_name"]
            for record in records
        )

    # 2. 选择两个不同层级的正常部门
    with allure.step("准备不同层级的上级部门数据"):

        root_dept = next(
            (
                record
                for record in records
                if record["level"] == 0
                and record["status"] == "正常"
                and name_counts[
                    record["dept_name"]
                ] == 1
            ),
            None
        )

        child_dept = next(
            (
                record
                for record in records
                if record["level"] > 0
                and record["status"] == "正常"
                and name_counts[
                    record["dept_name"]
                ] == 1
            ),
            None
        )

        assert root_dept is not None, (
            "未找到适合测试的根层部门"
        )

        assert child_dept is not None, (
            "未找到适合测试的非根层部门"
        )

        root_name = root_dept["dept_name"]
        child_name = child_dept["dept_name"]

        print(f"\n根层部门：{root_name}")
        print(f"非根层部门：{child_name}")

    # 3. 打开新增部门弹窗
    with allure.step("打开新增部门弹窗"):

        dept_page.open_add_dept_dialog()

    # 4. 选择根层部门
    with allure.step(f"选择根层部门：{root_name}"):

        dept_page.select_parent_dept(
            root_name
        )

        actual_parent = (
            dept_page.get_selected_parent_dept()
        )

        assert actual_parent == root_name, (
            f"根层部门选择异常：{actual_parent}"
        )

    # 5. 切换到非根层部门
    with allure.step(f"切换上级部门：{child_name}"):

        dept_page.select_parent_dept(
            child_name
        )

        actual_parent = (
            dept_page.get_selected_parent_dept()
        )

        assert actual_parent == child_name, (
            f"上级部门切换异常：{actual_parent}"
        )

    # 6. 再次切换回原来的根层部门
    with allure.step(f"恢复上级部门：{root_name}"):

        dept_page.select_parent_dept(
            root_name
        )

        actual_parent = (
            dept_page.get_selected_parent_dept()
        )

        assert actual_parent == root_name, (
            f"上级部门恢复异常：{actual_parent}"
        )

    # 7. 取消新增
    with allure.step("取消新增部门"):

        assert dept_page.cancel_add_dept()

@allure_case(
    feature="部门管理模块",
    story="新增部门",
    title="验证新增部门完整表单填写"
)
def test_fill_add_dept_form(dept_page):

    # 1. 保存初始部门列表
    with allure.step("保存新增前的部门列表"):

        original_records = (
            dept_page.wait_for_dept_records()
        )

        assert (
            dept_page.get_dept_row_counts()["hidden"]
            == 0
        )

        # 确认目标上级部门存在且名称唯一
        parent_records = [
            record
            for record in original_records
            if record["dept_name"] == "研发部门"
        ]

        assert len(parent_records) == 1, (
            "研发部门不存在或存在同名部门"
        )

        assert (
            parent_records[0]["status"] == "正常"
        )

    # 2. 准备完整测试数据
    suffix = uuid4().hex[:8]

    expected_values = {

        "parent_dept": "研发部门",

        "dept_name": f"auto_dept_{suffix}",

        "order_num": "99",

        "leader": "自动化测试",

        "phone": "13800138000",

        "email": "auto_dept@example.com",

        "status": "停用"
    }

    # 3. 打开新增部门弹窗
    with allure.step("打开新增部门弹窗"):

        dept_page.open_add_dept_dialog()

    # 4. 填写完整部门表单
    with allure.step("填写完整新增部门表单"):

        dept_page.fill_add_dept_form(
            **expected_values
        )

    # 5. 获取实际表单数据
    with allure.step("获取新增部门实际表单值"):

        actual_values = (
            dept_page.get_add_dept_form_values()
        )

        print(f"\n预期部门数据：{expected_values}")
        print(f"实际部门数据：{actual_values}")

    # 6. 验证全部字段
    with allure.step("验证完整部门表单填写正确"):

        assert (
            set(actual_values.keys())
            == set(expected_values.keys())
        ), "新增部门表单字段不完整"

        for field, expected in expected_values.items():

            actual = actual_values[field]

            assert actual == expected, (
                f"部门表单字段填写异常：{field}，"
                f"预期：{expected}，"
                f"实际：{actual}"
            )

    # 7. 切换部门状态
    with allure.step("将部门状态切换为正常"):

        dept_page.select_add_dept_status(
            "正常"
        )

        assert (
            dept_page.get_selected_dept_status()
            == "正常"
        )

    # 8. 验证状态切换不影响其他字段
    with allure.step("验证其他表单字段保持不变"):

        updated_expected_values = {
            **expected_values,
            "status": "正常"
        }

        updated_actual_values = (
            dept_page.get_add_dept_form_values()
        )

        assert (
            updated_actual_values
            == updated_expected_values
        ), (
            "切换部门状态影响了其他字段："
            f"{updated_actual_values}"
        )

    # 9. 取消新增，不提交数据库
    with allure.step("取消新增部门"):

        assert dept_page.cancel_add_dept(), (
            "新增部门弹窗未关闭"
        )

    # 10. 重新加载并验证部门列表没有发生变化
    with allure.step("验证取消新增后部门数据不变"):

        dept_page.driver.refresh()

        dept_page.wait_visible(
            dept_page.DEPT_NAME_INPUT
        )

        current_records = (
            dept_page.wait_for_dept_records()
        )

        assert (
            make_dept_snapshot(
                current_records,
                include_level=True
            )
            ==
            make_dept_snapshot(
                original_records,
                include_level=True
            )
        ), "取消新增后部门列表发生异常变化"

        assert not any(
            record["dept_name"]
            == expected_values["dept_name"]
            for record in current_records
        ), "取消新增后仍然出现测试部门"

@allure_case(
    feature="部门管理模块",
    story="新增部门",
    title="正常新增部门并验证父子关系及数据持久化"
)
def test_add_dept_success(
        dept_page,
        auto_dept_data
):

    # 1. 获取Fixture提供的测试数据
    dept_data = auto_dept_data

    dept_name = dept_data["dept_name"]

    parent_name = dept_data["parent_dept"]

    # 2. 执行新增部门
    with allure.step("填写并提交新增部门"):

        message = dept_page.add_dept(
            dept_data
        )

    # 3. 验证新增成功消息
    with allure.step("验证新增部门成功提示"):

        assert message == "新增成功", (
            f"新增部门失败，实际提示：{message}"
        )

    # 4. 验证新增部门弹窗关闭
    with allure.step("验证新增部门弹窗关闭"):

        assert (
            dept_page.wait_for_add_dept_dialog_closed()
        ), "新增部门弹窗未正常关闭"

    # 5. 刷新页面并精确查找新增部门
    with allure.step("刷新页面并查询新增部门"):

        context = dept_page.find_dept_by_name(
            dept_name
        )

        assert context is not None, (
            f"新增部门未保存成功：{dept_name}"
        )

        actual_record = context["record"]

        actual_parent = context["parent"]

        print(f"\n新增部门记录：{actual_record}")
        print(f"实际父部门记录：{actual_parent}")

    # 6. 验证部门列表中的业务字段
    with allure.step("验证新增部门列表数据"):

        assert (
            actual_record["dept_name"]
            == dept_data["dept_name"]
        )

        assert (
            actual_record["order_num"]
            == dept_data["order_num"]
        ), "新增部门排序值异常"

        assert (
            actual_record["status"]
            == dept_data["status"]
        ), "新增部门状态异常"

        assert actual_record["create_time"], (
            "新增部门创建时间为空"
        )

    # 7. 验证真实业务父子关系的UI展示
    with allure.step("验证新增部门上级关系"):

        assert actual_parent is not None, (
            "新增部门未挂载到上级部门"
        )

        assert (
            actual_parent["dept_name"]
            == parent_name
        ), (
            f"新增部门上级关系异常，"
            f"预期：{parent_name}，"
            f"实际：{actual_parent}"
        )

        assert (
            actual_record["level"]
            == actual_parent["level"] + 1
        ), "新增部门展示层级异常"

        assert context["has_children"] is False, (
            "新创建的部门不应该存在子部门"
        )

    # 8. 打开修改弹窗验证完整字段持久化
    with allure.step("重新打开部门详情验证保存数据"):

        dept_page.open_edit_dept_dialog(
            dept_name
        )

        actual_values = (
            dept_page.get_edit_dept_form_values()
        )

        print(f"\n预期部门数据：{dept_data}")
        print(f"实际保存数据：{actual_values}")

        assert actual_values == dept_data, (
            f"部门数据持久化验证失败，"
            f"预期：{dept_data}，"
            f"实际：{actual_values}"
        )

    # 9. 关闭修改弹窗，不提交修改
    with allure.step("关闭部门详情弹窗"):

        assert dept_page.cancel_edit_dept()

    # 10. 测试结束后由Fixture自动清理

@allure_case(
    feature="部门管理模块",
    story="新增部门异常校验",
    title="新增部门前端校验：{field}"
)
@pytest.mark.parametrize(
    "field, invalid_value, expected_error",
    [
        pytest.param(
            "parent_dept",
            "",
            "上级部门不能为空",
            id="parent_dept_empty"
        ),

        pytest.param(
            "dept_name",
            "",
            "部门名称不能为空",
            id="dept_name_empty"
        ),

        pytest.param(
            "order_num",
            "",
            "显示排序不能为空",
            id="order_num_empty"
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
def test_add_dept_form_validation(
        dept_page,
        dept_validation_scope,
        field,
        invalid_value,
        expected_error
):

    register = dept_validation_scope["register"]

    # 1. 准备并注册合法测试数据
    dept_data = register(
        make_valid_dept_data()
    )

    # 2. 打开并填写合法部门表单
    with allure.step("填写合法的新增部门表单"):

        dept_page.open_add_dept_dialog()

        dept_page.fill_add_dept_form(
            **dept_data
        )

        # 确认修改异常字段前所有数据正确
        assert (
            dept_page.get_add_dept_form_values()
            == dept_data
        ), "合法基础表单填写异常"

    # 3. 修改指定异常字段
    with allure.step(f"设置异常字段：{field}"):

        assert dept_page.set_invalid_dept_field(
            field,
            invalid_value
        )

    # 4. 点击确定按钮
    with allure.step("提交异常部门表单"):

        dept_page.click_add_dept_submit()

    # 5. 验证对应字段错误提示
    with allure.step("验证字段错误提示"):

        actual_error = dept_page.get_dept_form_error(
            field
        )

        assert actual_error == expected_error, (
            f"部门字段校验提示异常：{field}，"
            f"预期：{expected_error}，"
            f"实际：{actual_error}"
        )

    # 6. 验证弹窗仍然打开
    with allure.step("验证异常提交后弹窗仍然显示"):

        assert dept_page.is_add_dept_dialog_visible(), (
            "表单校验失败后弹窗异常关闭"
        )

    # 7. 取消新增
    with allure.step("取消新增部门"):

        assert dept_page.cancel_add_dept()

    # 8. 刷新并验证未产生异常业务数据
    with allure.step("验证异常提交未创建部门"):

        current_records = (
            dept_page.load_full_dept_records()
        )

        assert (
            make_dept_snapshot(
                current_records,
                include_level=True
            )
            == dept_validation_scope["baseline_snapshot"]
        ), "异常提交后部门数据发生变化"

@allure_case(
    feature="部门管理模块",
    story="新增部门异常校验",
    title="同一父部门下新增重复部门名称失败"
)
def test_add_duplicate_dept_name(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    # 1. 准备并创建原始测试部门
    original_data = register(
        make_valid_dept_data()
    )

    with allure.step("创建原始测试部门"):

        create_and_verify_dept(
            dept_page,
            original_data
        )

    # 2. 保存第一次新增后的数据基准
    baseline_records = (
        dept_page.load_full_dept_records()
    )

    baseline_snapshot = make_dept_snapshot(
        baseline_records,
        include_level=True
    )

    # 3. 生成第二份独立测试数据
    duplicate_data = make_valid_dept_data()

    # 仅复用部门名称和上级部门
    duplicate_data.update({
        "dept_name": original_data["dept_name"],
        "parent_dept": original_data["parent_dept"]
    })

    assert (
        duplicate_data["leader"]
        != original_data["leader"]
    )

    print(f"\n原始部门：{original_data}")
    print(f"重复提交数据：{duplicate_data}")

    # 4. 执行重复新增
    with allure.step("提交同级重复名称部门"):

        message = dept_page.add_dept(
            duplicate_data
        )

    # 5. 验证后端错误提示
    with allure.step("验证重复部门名称错误提示"):

        expected_message = (
            f"新增部门'{original_data['dept_name']}'"
            f"失败，部门名称已存在"
        )

        assert message == expected_message, (
            f"重复部门校验异常：{message}"
        )

    # 6. 验证弹窗仍然打开
    with allure.step("验证重复提交失败后弹窗状态"):

        assert dept_page.is_add_dept_dialog_visible()

    # 7. 取消重复新增
    with allure.step("取消重复新增部门"):

        assert dept_page.cancel_add_dept()

    # 8. 验证完整部门列表未发生变化
    with allure.step("验证未创建重复部门"):

        current_records = (
            dept_page.load_full_dept_records()
        )

        assert (
            make_dept_snapshot(
                current_records,
                include_level=True
            )
            == baseline_snapshot
        ), "重复提交后部门数据发生变化"

    # 9. 验证原始部门完整信息没有被覆盖
    with allure.step("验证原始部门数据未被覆盖"):

        dept_page.open_edit_dept_dialog(
            original_data["dept_name"],
            parent_name=original_data["parent_dept"]
        )

        actual_values = (
            dept_page.get_edit_dept_form_values()
        )

        assert actual_values == original_data, (
            f"原始部门数据被意外修改：{actual_values}"
        )

        assert dept_page.cancel_edit_dept()

@allure_case(
    feature="部门管理模块",
    story="新增部门异常校验",
    title="不同父部门下允许新增相同部门名称"
)
def test_add_same_name_under_different_parents(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    baseline_records = (
        dept_validation_scope["baseline_records"]
    )

    # 1. 生成第一份部门数据
    first_data = make_valid_dept_data()

    first_parent = first_data["parent_dept"]

    # 2. 动态选择另一个名称唯一的正常部门
    name_counts = Counter(
        record["dept_name"]
        for record in baseline_records
    )

    second_parent = next(
        (
            record["dept_name"]
            for record in baseline_records
            if record["dept_name"] != first_parent
            and record["status"] == "正常"
            and name_counts[record["dept_name"]] == 1
        ),
        None
    )

    assert second_parent is not None, (
        "未找到适合测试的第二个父部门"
    )

    # 3. 生成同名但不同父部门的数据
    second_data = make_valid_dept_data()

    second_data.update({
        "dept_name": first_data["dept_name"],
        "parent_dept": second_parent
    })

    # 4. 注册两份数据
    register(first_data)

    register(second_data)

    assert (
        first_data["parent_dept"]
        != second_data["parent_dept"]
    )

    assert (
        first_data["dept_name"]
        == second_data["dept_name"]
    )

    assert (
        first_data["leader"]
        != second_data["leader"]
    )

    # 5. 创建第一个部门
    with allure.step("在第一个父部门下创建测试部门"):

        create_and_verify_dept(
            dept_page,
            first_data
        )

    # 6. 在不同父部门下创建同名部门
    with allure.step("在第二个父部门下创建同名部门"):

        create_and_verify_dept(
            dept_page,
            second_data
        )

    # 7. 重新加载完整部门树
    with allure.step("验证两个同名部门同时存在"):

        records = (
            dept_page.load_full_dept_records()
        )

        dept_name = first_data["dept_name"]

        matched_records = [
            record
            for record in records
            if record["dept_name"] == dept_name
        ]

        assert len(matched_records) == 2, (
            f"同名部门数量异常：{matched_records}"
        )

    # 8. 验证两个部门所属父部门
    with allure.step("验证同名部门的父子关系独立"):

        first_context = (
            dept_page.get_scoped_dept_context(
                records,
                dept_name,
                first_parent
            )
        )

        second_context = (
            dept_page.get_scoped_dept_context(
                records,
                dept_name,
                second_parent
            )
        )

        assert first_context is not None

        assert second_context is not None

        assert (
            first_context["row_index"]
            != second_context["row_index"]
        )

    # 9. 分别验证完整部门信息
    with allure.step("验证两个同名部门没有互相覆盖"):

        for dept_data in (
            first_data,
            second_data
        ):

            dept_page.open_edit_dept_dialog(
                dept_data["dept_name"],
                parent_name=dept_data["parent_dept"]
            )

            actual_values = (
                dept_page.get_edit_dept_form_values()
            )

            assert actual_values == dept_data, (
                f"同名部门信息异常：{actual_values}"
            )

            assert dept_page.cancel_edit_dept()

@allure_case(
    feature="部门管理模块",
    story="新增部门异常校验",
    title="停用部门下禁止新增子部门"
)
def test_add_child_under_disabled_dept(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    # 1. 生成临时停用父部门
    parent_data = make_valid_dept_data()

    parent_data["status"] = "停用"

    register(parent_data)

    # 2. 生成临时子部门
    child_data = make_valid_dept_data()

    child_data["parent_dept"] = (
        parent_data["dept_name"]
    )

    register(child_data)

    # 3. 创建停用父部门
    with allure.step("创建停用状态的临时父部门"):

        parent_context = create_and_verify_dept(
            dept_page,
            parent_data
        )

        assert (
            parent_context["record"]["status"]
            == "停用"
        )

        assert parent_context["has_children"] is False

    # 4. 保存停用父部门创建后的数据
    baseline_records = (
        dept_page.load_full_dept_records()
    )

    baseline_snapshot = make_dept_snapshot(
        baseline_records,
        include_level=True
    )

    # 5. 尝试新增子部门
    with allure.step("尝试在停用部门下新增子部门"):

        message = dept_page.add_dept(
            child_data
        )

    # 6. 验证后端错误提示
    with allure.step("验证停用父部门业务限制"):

        assert message == "部门停用，不允许新增", (
            f"停用部门新增限制异常：{message}"
        )

    # 7. 验证新增失败后弹窗状态
    with allure.step("验证新增失败后弹窗仍然显示"):

        assert dept_page.is_add_dept_dialog_visible()

        assert dept_page.cancel_add_dept()

    # 8. 刷新并确认子部门未被创建
    with allure.step("验证停用部门下不存在新增子部门"):

        current_records = (
            dept_page.load_full_dept_records()
        )

        assert not any(
            record["dept_name"] == child_data["dept_name"]
            for record in current_records
        ), "停用部门下意外创建了子部门"

    # 9. 验证停用父部门仍然存在
    with allure.step("验证父部门状态和数据未被修改"):

        actual_parent = (
            dept_page.get_scoped_dept_context(
                current_records,
                parent_data["dept_name"],
                parent_data["parent_dept"]
            )
        )

        assert actual_parent is not None

        assert (
            actual_parent["record"]["status"]
            == "停用"
        )

        assert actual_parent["has_children"] is False

        assert (
            make_dept_snapshot(
                current_records,
                include_level=True
            )
            == baseline_snapshot
        ), "异常新增子部门影响了原有部门数据"


@allure_case(
    feature="部门管理模块",
    story="修改部门",
    title="修改部门基本信息并验证数据持久化"
)
def test_edit_dept_basic_info(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    # 1. 创建原始测试部门
    original_data = register(
        make_valid_dept_data()
    )

    with allure.step("创建原始测试部门"):

        original_context = create_and_verify_dept(
            dept_page,
            original_data
        )

        before_records = (
            dept_page.load_full_dept_records()
        )

    # 2. 准备修改后的数据
    suffix = uuid4().hex[:12]

    updated_data = {
        **original_data,

        "dept_name": f"auto_dept_{suffix}",

        "order_num": "88",

        "phone": "13900139000",

        "email": f"edit_{suffix}@example.com",

        "status": "停用"
    }

    old_name = original_data["dept_name"]

    new_name = updated_data["dept_name"]

    # 3. 提前注册修改后的部门身份
    with allure.step("注册修改后的测试部门"):

        register(updated_data)

        assert old_name != new_name

        assert (
            updated_data["leader"]
            == original_data["leader"]
        )

        assert not any(
            record["dept_name"] == new_name
            for record in before_records
        )

    # 4. 打开修改弹窗并验证原始数据
    with allure.step("验证修改前的部门数据回显"):

        dept_page.open_edit_dept_dialog(
            old_name
        )

        actual_values = (
            dept_page.get_edit_dept_form_values()
        )

        assert actual_values == original_data, (
            f"修改前表单回显异常：{actual_values}"
        )

    # 5. 修改部门表单
    with allure.step("修改部门基本信息"):

        dept_page.fill_edit_dept_form(
            **updated_data
        )

        actual_values = (
            dept_page.get_edit_dept_form_values()
        )

        assert actual_values == updated_data, (
            f"修改表单填写异常：{actual_values}"
        )

    # 6. 提交修改
    with allure.step("提交部门修改"):

        message = dept_page.submit_edit_dept()

        assert message == "修改成功", (
            f"修改部门失败：{message}"
        )

        assert (
            dept_page.wait_for_edit_dept_dialog_closed()
        )

    # 7. 验证修改后的数据持久化
    with allure.step("验证部门修改结果持久化"):

        updated_context, after_records = (
            assert_dept_persisted(
                dept_page,
                updated_data
            )
        )

    # 8. 验证原始部门名称已经不存在
    with allure.step("验证旧部门名称已消失"):

        assert not any(
            record["dept_name"] == old_name
            for record in after_records
        ), "修改名称后旧部门仍然存在"

    # 9. 验证没有变成新增操作
    with allure.step("验证部门数量及创建时间不变"):

        assert (
            len(after_records)
            == len(before_records)
        ), "修改部门导致记录总数变化"

        assert (
            updated_context["record"]["create_time"]
            ==
            original_context["record"]["create_time"]
        ), "修改部门后创建时间发生变化"

        assert (
            updated_context["record"]["level"]
            ==
            original_context["record"]["level"]
        ), "修改基本信息影响了部门层级"

    # 10. 验证其他部门不受影响
    with allure.step("验证非目标部门数据保持不变"):

        assert_other_depts_unchanged(
            before_records,
            after_records,
            old_name,
            new_name
        )

    print(f"\n修改前部门：{original_data}")
    print(f"修改后部门：{updated_data}")


@allure_case(
    feature="部门管理模块",
    story="修改部门",
    title="取消修改部门并验证原始数据保持不变"
)
def test_cancel_edit_dept(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    # 1. 创建测试部门
    original_data = register(
        make_valid_dept_data()
    )

    with allure.step("创建待修改的测试部门"):

        create_and_verify_dept(
            dept_page,
            original_data
        )

        before_records = (
            dept_page.load_full_dept_records()
        )

        before_snapshot = make_dept_snapshot(
            before_records,
            include_level=True
        )

    # 2. 准备计划修改的数据
    suffix = uuid4().hex[:12]

    modified_data = {
        **original_data,

        "dept_name": f"auto_dept_{suffix}",

        "order_num": "77",

        "phone": "13900139000",

        "email": f"cancel_{suffix}@example.com",

        "status": "停用"
    }

    # 即使本次不提交，也提前注册可能的异常身份
    register(modified_data)

    # 3. 打开修改弹窗
    with allure.step("打开修改部门弹窗"):

        dept_page.open_edit_dept_dialog(
            original_data["dept_name"]
        )

        assert (
            dept_page.get_edit_dept_form_values()
            == original_data
        )

    # 4. 修改表单但不提交
    with allure.step("填写新的部门信息但不提交"):

        dept_page.fill_edit_dept_form(
            **modified_data
        )

        actual_values = (
            dept_page.get_edit_dept_form_values()
        )

        assert actual_values == modified_data

        assert actual_values != original_data, (
            "表单数据没有实际发生修改"
        )

    # 5. 点击取消按钮
    with allure.step("取消部门修改"):

        assert dept_page.cancel_edit_dept(), (
            "取消修改后弹窗未关闭"
        )

    # 6. 重新加载部门并验证完整字段
    with allure.step("验证原始部门数据未被修改"):

        context, after_records = (
            assert_dept_persisted(
                dept_page,
                original_data
            )
        )

        assert context["record"]["dept_name"] == (
            original_data["dept_name"]
        )

    # 7. 验证修改后的名称不存在
    with allure.step("验证取消修改未产生新部门"):

        assert not any(
            record["dept_name"]
            == modified_data["dept_name"]
            for record in after_records
        ), "取消修改后出现了新的部门"

    # 8. 验证完整部门树未发生变化
    with allure.step("验证完整部门列表保持不变"):

        assert (
            make_dept_snapshot(
                after_records,
                include_level=True
            )
            == before_snapshot
        ), "取消修改后部门树数据发生变化"

@allure_case(
    feature="部门管理模块",
    story="修改部门",
    title="修改部门上级部门并验证树形关系"
)
def test_change_dept_parent(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    baseline_records = (
        dept_validation_scope["baseline_records"]
    )

    # 1. 准备原始测试部门
    original_data = make_valid_dept_data()

    dept_name = original_data["dept_name"]

    old_parent_name = original_data["parent_dept"]

    # 2. 动态选择名称唯一的正常根部门
    with allure.step("选择新的目标父部门"):

        name_counts = Counter(
            record["dept_name"]
            for record in baseline_records
        )

        new_parent = next(
            (
                record
                for record in baseline_records
                if record["level"] == 0

                and record["status"] == "正常"

                and record["dept_name"]
                != old_parent_name

                and name_counts[
                    record["dept_name"]
                ] == 1
            ),
            None
        )

        assert new_parent is not None, (
            "未找到适合迁移的目标父部门"
        )

        new_parent_name = new_parent["dept_name"]

        print(f"\n原父部门：{old_parent_name}")
        print(f"新父部门：{new_parent_name}")

    # 3. 准备迁移后的预期数据
    updated_data = {
        **original_data,
        "parent_dept": new_parent_name
    }

    # 4. 注册修改前后的两个身份
    register(original_data)

    register(updated_data)

    # 5. 创建原始测试部门
    with allure.step("创建待迁移的测试部门"):

        original_context = create_and_verify_dept(
            dept_page,
            original_data
        )

        before_records = (
            dept_page.load_full_dept_records()
        )

        assert (
            original_context["parent"]["dept_name"]
            == old_parent_name
        )

        assert original_context["has_children"] is False

    # 6. 验证新父部门下尚无目标部门
    with allure.step("验证迁移前的部门关系"):

        assert dept_page.get_scoped_dept_context(
            before_records,
            dept_name,
            new_parent_name
        ) is None

    # 7. 打开修改弹窗
    with allure.step("打开待迁移部门的修改弹窗"):

        dept_page.open_edit_dept_dialog(
            dept_name
        )

        assert (
            dept_page.get_edit_dept_form_values()
            == original_data
        )

    # 8. 只修改上级部门
    with allure.step(
        f"将部门迁移至：{new_parent_name}"
    ):

        dept_page.select_parent_dept(
            new_parent_name,
            editing=True
        )

        actual_values = (
            dept_page.get_edit_dept_form_values()
        )

        assert actual_values == updated_data, (
            f"切换上级部门影响了其他字段："
            f"{actual_values}"
        )

    # 9. 提交部门迁移
    with allure.step("提交上级部门修改"):

        message = dept_page.submit_edit_dept()

        assert message == "修改成功", (
            f"部门迁移失败：{message}"
        )

        assert (
            dept_page.wait_for_edit_dept_dialog_closed()
        )

    # 10. 验证迁移后完整持久化数据
    with allure.step("验证迁移后的完整部门信息"):

        updated_context, after_records = (
            assert_dept_persisted(
                dept_page,
                updated_data
            )
        )

    # 11. 验证原父部门下不再存在目标部门
    with allure.step("验证原父子关系已经解除"):

        assert dept_page.get_scoped_dept_context(
            after_records,
            dept_name,
            old_parent_name
        ) is None, "原父部门下仍然存在目标部门"

    # 12. 验证新父子关系
    with allure.step("验证新的父子关系正确建立"):

        new_context = (
            dept_page.get_scoped_dept_context(
                after_records,
                dept_name,
                new_parent_name
            )
        )

        assert new_context is not None

        assert (
            new_context["parent"]["dept_name"]
            == new_parent_name
        )

        assert (
            new_context["record"]["level"]
            == new_parent["level"] + 1
        )

    # 13. 验证目标部门仍然只有一条
    with allure.step("验证迁移没有产生重复记录"):

        matched_records = [
            record
            for record in after_records
            if record["dept_name"] == dept_name
        ]

        assert len(matched_records) == 1

        assert (
            len(after_records)
            == len(before_records)
        )

        assert (
            updated_context["record"]["create_time"]
            ==
            original_context["record"]["create_time"]
        )

    # 14. 验证非目标部门数据保持不变
    with allure.step("验证部门迁移的数据隔离"):

        assert_other_depts_unchanged(
            before_records,
            after_records,
            dept_name
        )

    print(
        f"\n迁移前层级："
        f"{original_context['record']['level']}"
    )

    print(
        f"迁移后层级："
        f"{updated_context['record']['level']}"
    )

@allure_case(
    feature="部门管理模块",
    story="删除部门",
    title="正常删除叶子部门并验证数据隔离"
)
def test_delete_dept_success(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    # 1. 注册测试部门
    dept_data = register(
        make_valid_dept_data()
    )

    dept_name = dept_data["dept_name"]

    # 2. 创建测试部门
    with allure.step("创建待删除的测试部门"):

        context = create_and_verify_dept(
            dept_page,
            dept_data
        )

        assert context["has_children"] is False

    # 3. 保存删除前完整部门列表
    with allure.step("保存删除前部门数据"):

        before_records = (
            dept_page.load_full_dept_records()
        )

        assert dept_page.get_dept_context(
            before_records,
            dept_name
        ) is not None

    # 4. 打开删除确认弹窗
    with allure.step("打开部门删除确认弹窗"):

        confirm_message = (
            dept_page.open_delete_dept_dialog(
                dept_data
            )
        )

        expected_message = (
            f'是否确认删除名称为"{dept_name}"的数据项？'
        )

        assert confirm_message == expected_message

    # 5. 确认删除
    with allure.step("确认删除测试部门"):

        message = dept_page.confirm_delete_dept(
            dept_name
        )

        assert message == "删除成功", (
            f"部门删除失败：{message}"
        )

    # 6. 刷新部门列表
    with allure.step("验证目标部门已被删除"):

        after_records = (
            dept_page.load_full_dept_records()
        )

        assert dept_page.get_dept_context(
            after_records,
            dept_name
        ) is None, (
            f"删除后目标部门仍然存在：{dept_name}"
        )

    # 7. 验证部门总数恰好减少一条
    with allure.step("验证部门数量变化"):

        assert (
            len(after_records)
            == len(before_records) - 1
        ), "删除后部门记录总数异常"

    # 8. 验证非目标部门保持不变
    with allure.step("验证删除操作的数据隔离"):

        assert_other_depts_unchanged(
            before_records,
            after_records,
            dept_name
        )

    # 9. 验证完整部门列表恢复至测试前
    with allure.step("验证部门列表恢复至初始状态"):

        assert (
            make_dept_snapshot(
                after_records,
                include_level=True
            )
            == dept_validation_scope["baseline_snapshot"]
        ), "删除后部门列表未恢复"

    print(f"\n部门删除成功：{dept_name}")

@allure_case(
    feature="部门管理模块",
    story="删除部门",
    title="取消删除部门并验证数据保持不变"
)
def test_cancel_delete_dept(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    # 1. 注册测试数据
    dept_data = register(
        make_valid_dept_data()
    )

    dept_name = dept_data["dept_name"]

    # 2. 创建测试部门
    with allure.step("创建待删除的测试部门"):

        create_and_verify_dept(
            dept_page,
            dept_data
        )

    # 3. 保存取消操作前的数据快照
    with allure.step("保存原始部门列表"):

        before_records = (
            dept_page.load_full_dept_records()
        )

        before_snapshot = make_dept_snapshot(
            before_records,
            include_level=True
        )

    # 4. 打开删除确认弹窗
    with allure.step("打开部门删除确认弹窗"):

        message = (
            dept_page.open_delete_dept_dialog(
                dept_data
            )
        )

        assert message == (
            f'是否确认删除名称为"{dept_name}"的数据项？'
        )

    # 5. 点击取消
    with allure.step("取消删除部门"):

        assert dept_page.cancel_delete_dept(), (
            "取消删除后确认弹窗未关闭"
        )

    # 6. 重新加载并验证目标部门完整数据
    with allure.step("验证目标部门仍然存在"):

        context, after_records = (
            assert_dept_persisted(
                dept_page,
                dept_data
            )
        )

        assert context["record"]["dept_name"] == dept_name

    # 7. 验证完整部门树保持不变
    with allure.step("验证取消删除未影响部门数据"):

        after_snapshot = make_dept_snapshot(
            after_records,
            include_level=True
        )

        assert after_snapshot == before_snapshot, (
            "取消删除后部门列表发生变化"
        )

    print(f"\n取消删除成功：{dept_name}")

@allure_case(
    feature="部门管理模块",
    story="删除部门",
    title="存在子部门时禁止删除父部门"
)
def test_delete_dept_with_children(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    # 1. 注册临时父部门
    parent_data = register(
        make_valid_dept_data()
    )

    parent_name = parent_data["dept_name"]

    # 2. 注册临时子部门
    child_data = make_valid_dept_data()

    child_data["parent_dept"] = parent_name

    register(child_data)

    child_name = child_data["dept_name"]

    # 3. 创建临时父部门
    with allure.step("创建临时父部门"):

        create_and_verify_dept(
            dept_page,
            parent_data
        )

    # 4. 创建临时子部门
    with allure.step("创建临时子部门"):

        create_and_verify_dept(
            dept_page,
            child_data
        )

    # 5. 保存完整部门列表
    with allure.step("保存父子部门创建后的数据"):

        before_records = (
            dept_page.load_full_dept_records()
        )

        before_snapshot = make_dept_snapshot(
            before_records,
            include_level=True
        )

    # 6. 验证父子关系
    with allure.step("验证临时部门父子关系"):

        parent_context = dept_page.get_dept_context(
            before_records,
            parent_name
        )

        child_context = dept_page.get_dept_context(
            before_records,
            child_name
        )

        assert parent_context is not None

        assert child_context is not None

        assert parent_context["has_children"] is True

        assert child_context["has_children"] is False

        assert (
            child_context["parent"]["dept_name"]
            == parent_name
        )

        assert (
            child_context["record"]["level"]
            == parent_context["record"]["level"] + 1
        )

    # 7. 打开父部门删除确认弹窗
    with allure.step("尝试删除存在子部门的父部门"):

        message = (
            dept_page.open_delete_dept_dialog(
                parent_data,
                expected_child_name=child_name
            )
        )

        assert message == (
            f'是否确认删除名称为"{parent_name}"的数据项？'
        )

    # 8. 确认删除并验证后端警告
    with allure.step("验证父部门删除受到业务限制"):

        message = dept_page.confirm_delete_dept(
            parent_name
        )

        assert message == (
            "存在下级部门,不允许删除"
        ), f"父部门删除限制异常：{message}"

    # 9. 重新加载部门列表
    with allure.step("验证删除失败后父子部门仍然存在"):

        after_records = (
            dept_page.load_full_dept_records()
        )

        actual_parent = dept_page.get_dept_context(
            after_records,
            parent_name
        )

        actual_child = dept_page.get_dept_context(
            after_records,
            child_name
        )

        assert actual_parent is not None, (
            "父部门被错误删除"
        )

        assert actual_child is not None, (
            "子部门被错误删除"
        )

        assert actual_parent["has_children"] is True

        assert (
            actual_child["parent"]["dept_name"]
            == parent_name
        ), "删除失败后父子关系发生变化"

    # 10. 验证完整部门列表保持不变
    with allure.step("验证异常删除未影响其他部门"):

        after_snapshot = make_dept_snapshot(
            after_records,
            include_level=True
        )

        assert after_snapshot == before_snapshot, (
            "异常删除父部门后，部门数据发生变化"
        )

    # 11. 验证父部门完整字段
    with allure.step("验证父部门完整数据未被修改"):

        dept_page.open_edit_dept_dialog(
            parent_name
        )

        try:

            actual_values = (
                dept_page.get_edit_dept_form_values()
            )

            assert actual_values == parent_data, (
                f"父部门数据发生变化：{actual_values}"
            )

        finally:

            dept_page.cancel_edit_dept()

    # 12. 验证子部门完整字段
    with allure.step("验证子部门完整数据未被修改"):

        assert_dept_persisted(
            dept_page,
            child_data
        )

    print(f"\n父部门删除限制验证成功：{parent_name}")
    print(f"子部门仍然存在：{child_name}")

@allure_case(
    feature="部门管理模块",
    story="父子部门综合测试",
    title="多级部门创建与整棵子树迁移"
)
def test_move_dept_subtree(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    baseline_records = (
        dept_validation_scope["baseline_records"]
    )

    # 1. 生成三级部门数据
    (
        parent_data,
        child_data,
        grandchild_data
    ) = make_dept_family_data()

    parent_name = parent_data["dept_name"]

    old_parent_name = parent_data["parent_dept"]

    child_name = child_data["dept_name"]

    grandchild_name = grandchild_data["dept_name"]

    # 2. 获取原父部门的正常祖先路径
    with allure.step("选择子树迁移目标"):

        ancestor_chain = get_normal_ancestor_chain(
            dept_page,
            baseline_records,
            old_parent_name
        )

        # 使用所属根部门作为迁移目标
        target_parent = ancestor_chain[-1]

        new_parent_name = target_parent["dept_name"]

        assert target_parent["level"] == 0

        assert new_parent_name != old_parent_name, (
            "迁移前后上级部门不能相同"
        )

    # 3. 准备迁移后的父部门身份
    moved_parent_data = {
        **parent_data,
        "parent_dept": new_parent_name
    }

    # 4. 按正确顺序提前注册
    with allure.step("注册三级部门及迁移后身份"):

        register(parent_data)

        register(moved_parent_data)

        register(child_data)

        register(grandchild_data)

    # 5. 创建完整三级部门树
    create_dept_family(
        dept_page,
        parent_data,
        child_data,
        grandchild_data
    )

    # 6. 保存迁移前部门树
    with allure.step("验证迁移前的三级部门关系"):

        before_records = (
            dept_page.load_full_dept_records()
        )

        parent_context = dept_page.get_dept_context(
            before_records,
            parent_name
        )

        child_context = dept_page.get_dept_context(
            before_records,
            child_name
        )

        grandchild_context = (
            dept_page.get_dept_context(
                before_records,
                grandchild_name
            )
        )

        assert parent_context is not None

        assert child_context is not None

        assert grandchild_context is not None

        assert parent_context["has_children"] is True

        assert child_context["has_children"] is True

        assert grandchild_context["has_children"] is False

        assert (
            parent_context["parent"]["dept_name"]
            == old_parent_name
        )

        assert (
            child_context["parent"]["dept_name"]
            == parent_name
        )

        assert (
            grandchild_context["parent"]["dept_name"]
            == child_name
        )

    # 7. 计算整棵子树的层级变化量
    old_level = parent_context["record"]["level"]

    new_level = target_parent["level"] + 1

    level_delta = new_level - old_level

    assert level_delta != 0, (
        "本次迁移无法有效验证层级变化"
    )

    print(f"\n原上级部门：{old_parent_name}")
    print(f"新上级部门：{new_parent_name}")
    print(f"预期层级变化量：{level_delta}")

    # 8. 打开父部门修改弹窗
    with allure.step("打开待迁移父部门的修改弹窗"):

        dept_page.open_edit_dept_dialog(
            parent_name
        )

        assert (
            dept_page.get_edit_dept_form_values()
            == parent_data
        )

    # 9. 修改父部门所属上级部门
    with allure.step("修改整棵子树的挂载位置"):

        dept_page.select_parent_dept(
            new_parent_name,
            editing=True
        )

        assert (
            dept_page.get_edit_dept_form_values()
            == moved_parent_data
        ), "迁移操作意外修改了其他表单字段"

    # 10. 提交迁移
    with allure.step("提交父部门迁移"):

        message = dept_page.submit_edit_dept()

        assert message == "修改成功", (
            f"整棵子树迁移失败：{message}"
        )

        assert (
            dept_page.wait_for_edit_dept_dialog_closed()
        )

    # 11. 整理迁移后的预期数据
    expected_family = [
        moved_parent_data,
        child_data,
        grandchild_data
    ]

    # 12. 验证整棵子树的迁移结果
    with allure.step("验证所有后代层级同步变化"):

        after_records = assert_family_records(
            dept_page,
            before_records,
            expected_family,
            level_delta=level_delta
        )

    # 13. 验证原挂载关系已经解除
    with allure.step("验证原父部门下不再存在目标节点"):

        assert dept_page.get_scoped_dept_context(
            after_records,
            parent_name,
            old_parent_name
        ) is None

    # 14. 验证完整字段持久化
    assert_family_details(
        dept_page,
        expected_family
    )

    # 15. 输出迁移前后层级变化
    for data in expected_family:

        dept_name = data["dept_name"]

        old_context = dept_page.get_dept_context(
            before_records,
            dept_name
        )

        new_context = dept_page.get_dept_context(
            after_records,
            dept_name
        )

        print(
            f"\n部门：{dept_name}，"
            f"原层级："
            f"{old_context['record']['level']}，"
            f"新层级："
            f"{new_context['record']['level']}"
        )

@allure_case(
    feature="部门管理模块",
    story="父子部门综合测试",
    title="多级部门状态限制及向上启用联动"
)
def test_dept_status_linkage(
        dept_page,
        dept_validation_scope
):

    register = dept_validation_scope["register"]

    baseline_records = (
        dept_validation_scope["baseline_records"]
    )

    # 1. 生成三级测试部门
    (
        parent_data,
        child_data,
        grandchild_data
    ) = make_dept_family_data()

    # 2. 确认基础祖先部门全部正常
    with allure.step("检查基础部门状态前置条件"):

        get_normal_ancestor_chain(
            dept_page,
            baseline_records,
            parent_data["parent_dept"]
        )

    # 3. 按照父子依赖顺序注册
    register(parent_data)

    register(child_data)

    register(grandchild_data)

    # 4. 创建三级部门
    create_dept_family(
        dept_page,
        parent_data,
        child_data,
        grandchild_data
    )

    # 5. 保存初始数据
    with allure.step("保存初始三级部门树"):

        before_records = (
            dept_page.load_full_dept_records()
        )

        original_family = [
            parent_data,
            child_data,
            grandchild_data
        ]

        assert_family_records(
            dept_page,
            before_records,
            original_family
        )

    # 6. 尝试停用具有正常后代的父部门
    with allure.step("验证存在正常后代时禁止停用父部门"):

        submit_dept_status_change(
            dept_page,
            parent_data,
            "停用",
            expected_message=(
                "该部门包含未停用的子部门！"
            )
        )

        # 异常操作后全部部门仍然正常
        assert_family_records(
            dept_page,
            before_records,
            original_family
        )

    # 7. 初始化当前预期部门数据
    current_family = [
        data.copy()
        for data in original_family
    ]

    # 8. 定义后续状态转换步骤
    transitions = [

        # 目标索引、新状态、操作后三个部门预期状态

        (
            2,
            "停用",
            ("正常", "正常", "停用")
        ),

        (
            1,
            "停用",
            ("正常", "停用", "停用")
        ),

        (
            0,
            "停用",
            ("停用", "停用", "停用")
        ),

        (
            0,
            "正常",
            ("正常", "停用", "停用")
        ),

        (
            0,
            "停用",
            ("停用", "停用", "停用")
        ),

        (
            2,
            "正常",
            ("正常", "正常", "正常")
        )
    ]

    # 9. 依次执行全部状态转换
    for (
        target_index,
        new_status,
        expected_statuses
    ) in transitions:

        target_data = current_family[target_index]

        dept_name = target_data["dept_name"]

        with allure.step(
            f"将部门 {dept_name} 设置为 {new_status}"
        ):

            # 确认本次确实需要发生状态变化
            assert (
                target_data["status"]
                != new_status
            )

            # 只操作当前目标部门
            submit_dept_status_change(
                dept_page,
                target_data,
                new_status
            )

            # 10. 构造整个子树的预期状态
            expected_family = [

                {
                    **data,
                    "status": expected_status
                }

                for data, expected_status in zip(
                    original_family,
                    expected_statuses,
                    strict=True
                )
            ]

            # 11. 验证三个部门的状态及关系
            assert_family_records(
                dept_page,
                before_records,
                expected_family
            )

            # 12. 更新下一步测试的预期基准
            current_family = expected_family

            print(
                f"\n操作部门：{dept_name}，"
                f"目标状态：{new_status}，"
                f"三个部门当前预期状态："
                f"{expected_statuses}"
            )

    # 13. 验证最终状态全部恢复正常
    with allure.step("验证孙部门启用后的祖先状态联动"):

        assert all(
            data["status"] == "正常"
            for data in current_family
        )

        final_records = assert_family_records(
            dept_page,
            before_records,
            original_family
        )

    # 14. 验证完整部门数据恢复至初始状态
    with allure.step("验证完整部门树数据恢复"):

        assert make_dept_snapshot(
            final_records,
            include_level=True
        ) == make_dept_snapshot(
            before_records,
            include_level=True
        )

    # 15. 重新读取三个部门的完整字段
    assert_family_details(
        dept_page,
        original_family
    )

    print("\n多级部门状态联动验证成功")