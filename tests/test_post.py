
import pytest
import allure

from uuid import uuid4
from pages.post_page import PostPage
from utils.allure_decorators import allure_case
from factories.data_factory import make_valid_post_data

pytestmark = [
    pytest.mark.ui,
    pytest.mark.regression
]



@pytest.fixture(scope="function")
def auto_post_data(post_page):
    """提供唯一岗位数据，并在测试结束后自动清理"""

    # ==========================
    # Setup：准备测试数据
    # ==========================

    post_data = make_valid_post_data()

    post_name = post_data["post_name"]
    post_code = post_data["post_code"]

    print(f"\n准备测试岗位：{post_name}")
    print(f"测试岗位编码：{post_code}")

    # 确认测试编码在执行前不存在
    assert post_page.find_post_by_code(
        post_code
    ) is None, (
        f"测试岗位编码已存在：{post_code}"
    )

    try:

        # 将测试数据交给测试函数
        yield post_data

    finally:

        # ==========================
        # Teardown：自动清理
        # ==========================

        print(f"\n开始清理测试岗位：{post_name}")

        with allure.step("自动清理测试岗位"):

            deleted = post_page.delete_test_post(
                post_code,
                post_name
            )

            if deleted:

                print(
                    f"测试岗位清理成功：{post_name}"
                )

            else:

                print(
                    f"测试岗位不存在，无需清理："
                    f"{post_name}"
                )


@pytest.fixture(scope="function")
def required_post_data(post_page, field):
    """为必填项异常测试准备数据并安全清理"""

    post_data = make_valid_post_data()

    post_name = post_data["post_name"]
    post_code = post_data["post_code"]

    print(f"\n准备测试岗位：{post_name}")
    print(f"本次清空字段：{field}")

    # 1. 确认两个唯一标识均不存在
    assert post_page.find_post_by_code(
        post_code
    ) is None

    assert post_page.find_post_by_name(
        post_name
    ) is None

    try:

        yield post_data

    finally:

        # 2. 安全检查
        assert post_name.startswith("auto_post_")
        assert post_code.startswith("autopost")

        # 3. 根据未被清空的唯一字段查询
        if field == "post_code":

            find_record = post_page.find_post_by_name
            identity = post_name

        else:

            find_record = post_page.find_post_by_code
            identity = post_code

        record = find_record(identity)

        # 4. 正常情况下不应产生任何记录
        if record is None:

            print(
                f"测试岗位不存在，无需清理：{post_name}"
            )

        else:

            # 5. 如果系统意外创建了异常岗位，
            # 检查是否确实属于本次测试数据

            allowed_names = (
                ("", post_name)
                if field == "post_name"
                else (post_name,)
            )

            allowed_codes = (
                ("", post_code)
                if field == "post_code"
                else (post_code,)
            )

            assert record["post_name"] in allowed_names
            assert record["post_code"] in allowed_codes

            # 6. 根据岗位编号执行安全删除
            message = post_page.delete_post_by_id(
                record["post_id"]
            )

            assert message == "删除成功", (
                f"异常岗位清理失败：{message}"
            )

            # 7. 验证删除结果
            assert find_record(identity) is None, (
                f"异常岗位仍然存在：{identity}"
            )

            print(
                f"意外创建的测试岗位已清理：{identity}"
            )


@pytest.fixture(scope="function")
def duplicate_post_data(
        post_page,
        auto_post_data,
        duplicate_field
):
    """准备重复校验数据，并清理意外创建的岗位"""

    # ==========================
    # Setup：准备第二组测试数据
    # ==========================

    original_data = auto_post_data

    # 生成另一组唯一岗位数据
    duplicate_data = make_valid_post_data()

    # 根据参数指定重复字段
    duplicate_data[duplicate_field] = (
        original_data[duplicate_field]
    )

    # 确定未重复的唯一字段及对应查询方法
    if duplicate_field == "post_name":

        unique_field = "post_code"

        find_record = post_page.find_post_by_code

    elif duplicate_field == "post_code":

        unique_field = "post_name"

        find_record = post_page.find_post_by_name

    else:

        raise ValueError(
            f"不支持的重复字段：{duplicate_field}"
        )

    unique_value = duplicate_data[unique_field]

    # 确保只有指定字段重复
    assert (
        duplicate_data[duplicate_field]
        == original_data[duplicate_field]
    )

    assert (
        unique_value
        != original_data[unique_field]
    )

    # 确认原始岗位名称尚不存在
    assert post_page.find_post_by_name(
        original_data["post_name"]
    ) is None

    # 确认第二组数据的唯一标识尚不存在
    assert find_record(unique_value) is None, (
        f"第二组测试数据的唯一标识已存在："
        f"{unique_value}"
    )

    # 保存第二组数据的身份信息
    post_name = duplicate_data["post_name"]
    post_code = duplicate_data["post_code"]

    print(f"\n重复校验字段：{duplicate_field}")
    print(f"原始岗位数据：{original_data}")
    print(f"重复岗位数据：{duplicate_data}")

    try:

        yield duplicate_data

    finally:

        # ==========================
        # Teardown：清理第二组数据
        # ==========================

        print(
            f"\n检查重复提交产生的数据："
            f"{unique_value}"
        )

        # 安全检查
        assert post_name.startswith("auto_post_")
        assert post_code.startswith("autopost")

        # 通过未重复的字段精确查询
        record = find_record(unique_value)

        if record is None:

            print(
                "重复岗位未被创建，无需清理"
            )

        else:

            # 核对完整身份，防止误删
            assert record["post_name"] == post_name

            assert record["post_code"] == post_code

            # 如果系统意外允许重复新增，
            # 则删除第二次提交产生的记录
            message = post_page.delete_post_by_id(
                record["post_id"]
            )

            assert message == "删除成功", (
                f"重复岗位清理失败：{message}"
            )

            # 再次查询确认删除结果
            assert find_record(unique_value) is None, (
                f"重复岗位仍然存在：{unique_value}"
            )

            print(
                f"意外创建的重复岗位已清理："
                f"{unique_value}"
            )


@pytest.fixture(scope="function")
def edit_post_data(post_page):
    """准备岗位修改数据，并安全清理测试岗位"""

    # 1. 生成修改前后的两组数据
    original_data = make_valid_post_data()

    updated_data = make_valid_post_data()

    updated_data.update({
        "post_sort": 100,
        "status": "停用",
        "remark": "Web自动化修改后的岗位"
    })

    # 2. 确认两组唯一标识均不存在
    for data in (original_data, updated_data):

        assert post_page.find_post_by_code(
            data["post_code"]
        ) is None

        assert post_page.find_post_by_name(
            data["post_name"]
        ) is None

    # 3. 保存测试数据及岗位 ID
    context = {
        "original": original_data,
        "updated": updated_data,
        "post_id": None
    }

    # 提前记录所有允许清理的名称和编码
    allowed_names = {
        original_data["post_name"],
        updated_data["post_name"]
    }

    allowed_codes = {
        original_data["post_code"],
        updated_data["post_code"]
    }

    print(f"\n修改前岗位数据：{original_data}")
    print(f"修改后岗位数据：{updated_data}")

    try:

        yield context

    finally:

        print("\n开始清理岗位修改测试数据")

        cleanup_errors = []

        # 优先检查修改后的编码，再检查原始编码
        for post_code in (
            updated_data["post_code"],
            original_data["post_code"]
        ):

            try:

                # 安全检查
                assert post_code.startswith("autopost")

                assert all(
                    name.startswith("auto_post_")
                    for name in allowed_names
                )

                # 刷新页面并精确查询
                record = post_page.find_post_by_code(
                    post_code
                )

                if record is None:
                    continue

                # 验证数据身份
                assert (
                    record["post_name"] in allowed_names
                ), f"岗位名称不属于本次测试：{record}"

                assert (
                    record["post_code"] in allowed_codes
                ), f"岗位编码不属于本次测试：{record}"

                # 如果已记录原始ID，必须核对ID一致
                if context["post_id"] is not None:

                    assert (
                        record["post_id"]
                        == context["post_id"]
                    ), f"岗位ID不匹配，停止删除：{record}"

                else:

                    # 尚未记录ID时，只允许清理原始数据
                    assert (
                        record["post_name"]
                        == original_data["post_name"]
                        and record["post_code"]
                        == original_data["post_code"]
                    ), f"无法确认岗位身份：{record}"

                # 根据岗位ID安全删除
                message = post_page.delete_post_by_id(
                    record["post_id"]
                )

                assert message == "删除成功", (
                    f"岗位清理失败：{message}"
                )

                # 再次确认删除结果
                assert post_page.find_post_by_code(
                    post_code
                ) is None

                print(
                    f"测试岗位清理成功："
                    f"{record['post_name']}，"
                    f"ID={record['post_id']}"
                )

            except Exception as exc:

                # 一个编码清理失败时，
                # 仍继续检查另一个编码
                cleanup_errors.append(
                    f"{post_code}: {exc!r}"
                )

        # 清理异常不能被静默忽略
        assert not cleanup_errors, (
            f"岗位测试数据清理异常：{cleanup_errors}"
        )


@pytest.fixture(scope="function")
def batch_post_data(post_page):
    """准备多个测试岗位，并在测试结束后逐个清理"""

    # 1. 生成本次批量测试的唯一标识
    batch_suffix = uuid4().hex[:12]

    batch_keyword = f"autopost{batch_suffix}"

    # 2. 生成三组具有共同编码前缀的数据
    posts = []

    for index in range(1, 4):

        post_data = make_valid_post_data()

        post_data.update({
            "post_name": (
                f"auto_post_{batch_suffix}_{index}"
            ),
            "post_code": (
                f"{batch_keyword}{index}"
            ),
            "post_sort": 99 + index,
            "remark": (
                f"Web自动化批量删除测试岗位{index}"
            )
        })

        posts.append(post_data)

    # 3. 确认所有数据标识尚不存在
    for post_data in posts:

        assert post_page.find_post_by_code(
            post_data["post_code"]
        ) is None

        assert post_page.find_post_by_name(
            post_data["post_name"]
        ) is None

        print(
            f"\n准备批量测试岗位："
            f"{post_data['post_name']}"
        )

    # 4. 准备测试上下文
    context = {
        "keyword": batch_keyword,
        "posts": posts
    }

    try:

        yield context

    finally:

        # 5. 无论测试成功还是失败，
        # 都逐一检查全部测试岗位

        print("\n开始清理批量测试岗位")

        cleanup_errors = []

        for post_data in reversed(posts):

            post_name = post_data["post_name"]
            post_code = post_data["post_code"]

            try:

                # 复用已验证的安全删除方法
                deleted = post_page.delete_test_post(
                    post_code,
                    post_name
                )

                if deleted:

                    print(
                        f"测试岗位清理成功："
                        f"{post_name}"
                    )

                else:

                    print(
                        f"测试岗位不存在，无需清理："
                        f"{post_name}"
                    )

            except Exception as exc:

                cleanup_errors.append(
                    f"{post_code}: {exc!r}"
                )

        # 6. 所有数据都尝试清理后，
        # 统一报告清理异常
        assert not cleanup_errors, (
            f"批量岗位数据清理异常："
            f"{cleanup_errors}"
        )




@allure_case(
    feature="岗位管理模块",
    story="岗位页面",
    title="验证岗位管理页面正常打开"
)
def test_open_post_management(post_page):

    with allure.step("验证岗位管理页面正常显示"):

        assert post_page.is_post_management_page(), (
            "岗位管理页面未正常打开，"
            "查询区域或表格元素未显示"
        )



def make_missing_post_keyword():
    """生成极不可能存在的岗位查询关键词"""

    return f"zz{uuid4().hex[:12]}"


@allure_case(
    feature="岗位管理模块",
    story="岗位查询",
    title="根据岗位编码查询已存在的岗位"
)
def test_search_post_by_code(post_page):

    # 1. 获取初始岗位列表
    with allure.step("获取初始岗位列表"):

        baseline_records = (
            post_page.wait_for_post_records()
        )

    # 2. 获取已知岗位及其实际编码
    with allure.step("获取项目经理岗位编码"):

        target_post = next(
            (
                record
                for record in baseline_records
                if record["post_name"] == "项目经理"
            ),
            None
        )

        assert target_post is not None, (
            "初始列表中不存在项目经理岗位"
        )

        keyword = target_post["post_code"]

        assert keyword, "岗位编码不能为空"

    # 3. 建立无数据的初始状态
    with allure.step("查询不存在的岗位编码"):

        post_page.search_posts(
            post_code=make_missing_post_keyword()
        )

        assert post_page.wait_for_empty_result()

    # 4. 执行岗位编码查询
    with allure.step(f"查询岗位编码：{keyword}"):

        post_page.search_posts(
            post_code=keyword
        )

        actual_records = (
            post_page.wait_for_post_records()
        )

    # 5. 验证查询结果
    with allure.step("验证岗位编码查询结果"):

        assert any(
            record["post_id"] == target_post["post_id"]
            for record in actual_records
        ), "未查询到目标岗位"

        assert all(
            keyword.casefold()
            in record["post_code"].casefold()
            for record in actual_records
        ), f"存在不符合编码查询条件的岗位：{actual_records}"


@allure_case(
    feature="岗位管理模块",
    story="岗位查询",
    title="根据部分岗位名称进行模糊查询"
)
def test_search_post_by_name(post_page):

    # 1. 等待初始岗位列表加载
    with allure.step("等待初始岗位列表加载"):

        post_page.wait_for_post_records()

    # 2. 准备测试数据
    keyword = "项目"

    expected_name = "项目经理"

    # 3. 建立无数据状态
    with allure.step("查询不存在的岗位名称"):

        post_page.search_posts(
            post_name=make_missing_post_keyword()
        )

        assert post_page.wait_for_empty_result()

    # 4. 执行模糊查询
    with allure.step(f"根据岗位名称查询：{keyword}"):

        post_page.search_posts(
            post_name=keyword
        )

        actual_records = (
            post_page.wait_for_post_records()
        )

    # 5. 提取岗位名称
    actual_names = [
        record["post_name"]
        for record in actual_records
    ]

    # 6. 验证查询结果
    with allure.step("验证岗位名称模糊查询结果"):

        assert expected_name in actual_names, (
            f"未查询到目标岗位：{expected_name}"
        )

        assert all(
            keyword in name
            for name in actual_names
        ), f"存在不符合查询条件的岗位：{actual_names}"


@allure_case(
    feature="岗位管理模块",
    story="岗位查询",
    title="重置岗位查询条件并恢复列表"
)
def test_reset_post_search(post_page):

    # 1. 保存初始岗位列表
    with allure.step("保存初始岗位列表"):

        original_records = (
            post_page.wait_for_post_records()
        )

        original_ids = {
            record["post_id"]
            for record in original_records
        }

    # 2. 设置查询条件
    with allure.step("设置岗位编码和名称查询条件"):

        keyword = make_missing_post_keyword()

        post_page.search_posts(
            post_code=keyword,
            post_name=keyword
        )

        assert post_page.wait_for_empty_result()

    # 3. 验证查询条件已填写
    with allure.step("验证当前查询条件"):

        actual_values = (
            post_page.get_search_form_values()
        )

        assert actual_values["post_code"] == keyword

        assert actual_values["post_name"] == keyword

    # 4. 点击重置按钮
    with allure.step("重置岗位查询条件"):

        post_page.reset_search()

        current_records = (
            post_page.wait_for_post_records()
        )

    # 5. 验证查询条件全部清空
    with allure.step("验证查询条件已清空"):

        actual_values = (
            post_page.get_search_form_values()
        )

        expected_values = {
            "post_code": "",
            "post_name": "",
            "status": ""
        }

        assert actual_values == expected_values, (
            f"查询条件未正确清空：{actual_values}"
        )

    # 6. 验证岗位列表恢复
    with allure.step("验证岗位列表恢复正常"):

        current_ids = {
            record["post_id"]
            for record in current_records
        }

        assert current_ids == original_ids, (
            f"岗位列表恢复异常，"
            f"原始编号：{original_ids}，"
            f"当前编号：{current_ids}"
        )


@allure_case(
    feature="岗位管理模块",
    story="岗位查询",
    title="根据岗位状态进行正反向筛选"
)
def test_filter_post_by_status(post_page):

    # 1. 获取初始岗位列表
    with allure.step("获取初始岗位列表"):

        baseline_records = (
            post_page.wait_for_post_records()
        )

    # 2. 获取一个正常状态的岗位
    with allure.step("获取正常状态的目标岗位"):

        target_post = next(
            (
                record
                for record in baseline_records
                if record["status"] == "正常"
            ),
            None
        )

        assert target_post is not None, (
            "初始列表中不存在正常状态的岗位"
        )

        post_id = target_post["post_id"]
        post_code = target_post["post_code"]
        post_name = target_post["post_name"]

    # 3. 建立无数据状态
    with allure.step("查询不存在的岗位"):

        post_page.search_posts(
            post_code=make_missing_post_keyword()
        )

        assert post_page.wait_for_empty_result()

    # 4. 不限制状态，查询目标岗位
    with allure.step("确认目标岗位存在且状态正常"):

        post_page.search_posts(
            post_code=post_code,
            post_name=post_name
        )

        records = post_page.wait_for_post_records()

        assert len(records) == 1, (
            f"前置条件不满足，目标查询结果不唯一："
            f"{records}"
        )

        assert records[0]["post_id"] == post_id

        assert records[0]["status"] == "正常"

    # 5. 选择停用状态，执行反向筛选
    with allure.step("使用停用状态筛选正常岗位"):

        post_page.search_posts(
            post_code=post_code,
            post_name=post_name,
            status="停用"
        )

        actual_values = (
            post_page.get_search_form_values()
        )

        assert actual_values["status"] == "停用"

        assert post_page.wait_for_empty_result(), (
            "正常岗位不应出现在停用状态的查询结果中"
        )

    # 6. 选择正常状态，执行正向筛选
    with allure.step("使用正常状态重新查询岗位"):

        post_page.search_posts(
            post_code=post_code,
            post_name=post_name,
            status="正常"
        )

        actual_values = (
            post_page.get_search_form_values()
        )

        assert actual_values["status"] == "正常"

        actual_records = (
            post_page.wait_for_post_records()
        )

    # 7. 验证筛选结果
    with allure.step("验证正常岗位筛选结果"):

        assert len(actual_records) == 1, (
            f"岗位查询结果数量异常：{actual_records}"
        )

        assert actual_records[0]["post_id"] == post_id, (
            "未查询到原始目标岗位"
        )

        assert all(
            record["status"] == "正常"
            for record in actual_records
        ), (
            f"存在不符合正常状态的岗位："
            f"{actual_records}"
        )

    # 8. 重置查询条件
    with allure.step("重置岗位状态及其他查询条件"):

        post_page.reset_search()

        actual_values = (
            post_page.get_search_form_values()
        )

        assert actual_values == {
            "post_code": "",
            "post_name": "",
            "status": ""
        }, f"查询条件未正确重置：{actual_values}"


@allure_case(
    feature="岗位管理模块",
    story="新增岗位",
    title="正常新增岗位并验证持久化"
)
def test_add_post_success(
        post_page,
        auto_post_data
):

    # 1. 获取唯一测试数据
    post_data = auto_post_data

    post_name = post_data["post_name"]
    post_code = post_data["post_code"]

    # 2. 执行新增岗位业务
    with allure.step("填写并提交新增岗位表单"):

        message = post_page.add_post(
            post_data
        )

    # 3. 验证新增成功提示
    with allure.step("验证新增成功消息"):

        assert message == "新增成功", (
            f"岗位新增失败，实际提示：{message}"
        )

    # 4. 验证新增弹窗关闭
    with allure.step("验证新增岗位弹窗正常关闭"):

        assert (
            post_page.wait_for_add_post_dialog_closed()
        ), "新增岗位弹窗未正常关闭"

    # 5. 重新加载页面并查询新增岗位
    with allure.step("重新加载页面并查询新增岗位"):

        actual_record = post_page.find_post_by_code(
            post_code
        )

        assert actual_record is not None, (
            f"未查询到本次新增的岗位：{post_code}"
        )

    # 6. 验证岗位名称
    with allure.step("验证岗位名称正确保存"):

        assert (
            actual_record["post_name"]
            == post_name
        ), f"岗位名称保存异常：{actual_record}"

    # 7. 验证岗位编码
    with allure.step("验证岗位编码正确保存"):

        assert (
            actual_record["post_code"]
            == post_code
        ), f"岗位编码保存异常：{actual_record}"

    # 8. 验证岗位排序
    with allure.step("验证岗位排序正确保存"):

        assert (
            actual_record["post_sort"]
            == str(post_data["post_sort"])
        ), f"岗位排序保存异常：{actual_record}"

    # 9. 验证岗位状态
    with allure.step("验证岗位状态正确保存"):

        assert (
            actual_record["status"]
            == post_data["status"]
        ), f"岗位状态保存异常：{actual_record}"

    # 10. 验证系统生成了岗位编号
    with allure.step("验证岗位编号正确生成"):

        assert actual_record["post_id"].isdigit(), (
            f"岗位编号异常：{actual_record}"
        )

        assert int(actual_record["post_id"]) > 0

    print(f"\n新增岗位验证成功：{actual_record}")


@allure_case(
    feature="岗位管理模块",
    story="新增岗位异常校验",
    title="新增岗位必填项校验"
)
@pytest.mark.parametrize(
    "field, expected_error",
    [
        pytest.param(
            "post_name",
            "岗位名称不能为空",
            id="post_name_empty"
        ),

        pytest.param(
            "post_code",
            "岗位编码不能为空",
            id="post_code_empty"
        ),

        pytest.param(
            "post_sort",
            "岗位顺序不能为空",
            id="post_sort_empty"
        )
    ]
)
def test_add_post_required_fields(
        post_page,
        required_post_data,
        field,
        expected_error
):

    # 1. 获取合法测试数据
    post_data = required_post_data

    # 2. 打开新增岗位弹窗
    with allure.step("打开新增岗位弹窗"):

        post_page.open_add_post_dialog()

    # 3. 首先填写完整合法数据
    with allure.step("填写完整合法岗位数据"):

        post_page.fill_add_post_form(
            **post_data
        )

    # 4. 单独清空本次需要验证的字段
    with allure.step(f"清空必填字段：{field}"):

        assert post_page.clear_add_post_field(
            field
        )

        locator = (
            post_page.ADD_POST_FORM_INPUTS[field]
        )

        actual_value = post_page.get_value(
            locator
        )

        assert actual_value == "", (
            f"目标字段未清空：{actual_value}"
        )

    # 5. 点击确定按钮
    with allure.step("提交缺少必填项的岗位表单"):

        post_page.click_add_post_submit()

    # 6. 获取并验证字段错误提示
    with allure.step("验证必填项错误提示"):

        actual_error = post_page.get_post_form_error(
            field
        )

        assert actual_error == expected_error, (
            f"必填项校验异常，"
            f"字段：{field}，"
            f"预期：{expected_error}，"
            f"实际：{actual_error}"
        )

    # 7. 验证新增弹窗仍然打开
    with allure.step("验证校验失败后弹窗仍然打开"):

        assert post_page.is_visible(
            post_page.ADD_POST_DIALOG
        ), "新增岗位弹窗异常关闭"

    # 8. 取消新增
    with allure.step("取消异常岗位新增"):

        assert post_page.cancel_add_post()

    # 9. 验证没有产生异常岗位记录
    with allure.step("验证异常岗位未被创建"):

        if field == "post_code":

            record = post_page.find_post_by_name(
                post_data["post_name"]
            )

        else:

            record = post_page.find_post_by_code(
                post_data["post_code"]
            )

        assert record is None, (
            f"必填项校验失败后仍然创建了岗位："
            f"{record}"
        )



@allure_case(
    feature="岗位管理模块",
    story="新增岗位异常校验",
    title="新增岗位名称与编码重复校验"
)
@pytest.mark.parametrize(
    "duplicate_field, error_suffix",
    [
        pytest.param(
            "post_name",
            "岗位名称已存在",
            id="duplicate_post_name"
        ),

        pytest.param(
            "post_code",
            "岗位编码已存在",
            id="duplicate_post_code"
        )
    ]
)
def test_add_duplicate_post(
        post_page,
        auto_post_data,
        duplicate_post_data,
        duplicate_field,
        error_suffix
):

    # 1. 获取两组测试数据
    original_data = auto_post_data

    duplicate_data = duplicate_post_data

    original_code = original_data["post_code"]

    # 2. 创建原始岗位
    with allure.step("正常创建原始测试岗位"):

        message = post_page.add_post(
            original_data
        )

        assert message == "新增成功", (
            f"原始岗位创建失败：{message}"
        )

        assert (
            post_page.wait_for_add_post_dialog_closed()
        )

    # 3. 查询并保存原始岗位记录
    with allure.step("确认原始岗位已成功创建"):

        original_record = post_page.find_post_by_code(
            original_code
        )

        assert original_record is not None, (
            "未查询到原始测试岗位"
        )

        assert (
            original_record["post_name"]
            == original_data["post_name"]
        )

        original_id = original_record["post_id"]

    # 4. 确认重复测试数据符合设计要求
    with allure.step("验证只有目标字段重复"):

        assert (
            duplicate_data[duplicate_field]
            == original_data[duplicate_field]
        )

        unique_field = (
            "post_code"
            if duplicate_field == "post_name"
            else "post_name"
        )

        assert (
            duplicate_data[unique_field]
            != original_data[unique_field]
        )

    # 5. 第二次提交重复岗位
    with allure.step(
        f"提交重复字段为 {duplicate_field} 的岗位"
    ):

        message = post_page.add_post(
            duplicate_data
        )

    # 6. 验证后端错误消息
    with allure.step("验证重复岗位错误提示"):

        expected_message = (
            f"新增岗位'{duplicate_data['post_name']}'"
            f"失败，{error_suffix}"
        )

        assert message == expected_message, (
            f"重复岗位校验异常，"
            f"预期：{expected_message}，"
            f"实际：{message}"
        )

    # 7. 验证异常提交后弹窗仍然打开
    with allure.step("验证新增岗位弹窗仍然打开"):

        assert post_page.is_visible(
            post_page.ADD_POST_DIALOG
        ), "重复校验失败后弹窗异常关闭"

    # 8. 取消新增
    with allure.step("取消重复岗位新增"):

        assert post_page.cancel_add_post()

    # 9. 验证重复岗位未被创建
    with allure.step("验证第二组岗位数据未被创建"):

        if duplicate_field == "post_name":

            duplicate_record = (
                post_page.find_post_by_code(
                    duplicate_data["post_code"]
                )
            )

        else:

            duplicate_record = (
                post_page.find_post_by_name(
                    duplicate_data["post_name"]
                )
            )

        assert duplicate_record is None, (
            f"重复校验失败后仍然创建了岗位："
            f"{duplicate_record}"
        )

    # 10. 重新查询原始岗位
    with allure.step("验证原始岗位仍然存在"):

        current_record = post_page.find_post_by_code(
            original_code
        )

        assert current_record is not None, (
            "原始岗位意外消失"
        )

        assert current_record["post_id"] == original_id, (
            "原始岗位编号发生变化"
        )

    # 11. 验证原始岗位列表数据未被修改
    with allure.step("验证原始岗位数据未受影响"):

        assert current_record == original_record, (
            f"原始岗位数据发生变化，"
            f"修改前：{original_record}，"
            f"当前：{current_record}"
        )

def make_expected_post_form(post_data):
    """将测试数据转换为表单预期值"""

    return {
        **post_data,
        "post_sort": str(post_data["post_sort"])
    }


@allure_case(
    feature="岗位管理模块",
    story="岗位修改",
    title="修改岗位基本信息并验证数据持久化"
)
def test_edit_post_success(
        post_page,
        edit_post_data
):

    # 1. 获取修改前后的测试数据
    original_data = edit_post_data["original"]

    updated_data = edit_post_data["updated"]

    original_code = original_data["post_code"]

    updated_code = updated_data["post_code"]

    # 2. 创建原始测试岗位
    with allure.step("创建原始测试岗位"):

        message = post_page.add_post(
            original_data
        )

        assert message == "新增成功"

        assert (
            post_page.wait_for_add_post_dialog_closed()
        )

    # 3. 查询原始岗位并保存ID
    with allure.step("查询原始岗位并记录岗位ID"):

        original_record = (
            post_page.find_post_by_code(
                original_code
            )
        )

        assert original_record is not None

        assert (
            original_record["post_name"]
            == original_data["post_name"]
        )

        post_id = original_record["post_id"]

        assert post_id.isdigit()
        assert int(post_id) > 0

        # 将原始岗位ID记录到Fixture上下文
        edit_post_data["post_id"] = post_id

    # 4. 打开修改岗位弹窗
    with allure.step("打开修改岗位弹窗"):

        post_page.open_edit_post_dialog(
            post_id
        )

    # 5. 验证修改前数据回显
    with allure.step("验证原始岗位表单数据回显"):

        actual_form = post_page.get_post_form_values(
            editing=True
        )

        expected_form = make_expected_post_form(
            original_data
        )

        assert actual_form == expected_form, (
            f"岗位数据回显异常，"
            f"预期：{expected_form}，"
            f"实际：{actual_form}"
        )

    # 6. 修改全部岗位字段
    with allure.step("修改岗位名称、编码、排序、状态和备注"):

        post_page.fill_edit_post_form(
            updated_data
        )

    # 7. 验证修改后的表单数据
    with allure.step("验证修改后的表单数据"):

        actual_form = post_page.get_post_form_values(
            editing=True
        )

        expected_form = make_expected_post_form(
            updated_data
        )

        assert actual_form == expected_form, (
            f"修改后的表单数据异常：{actual_form}"
        )

    # 8. 提交修改
    with allure.step("提交岗位修改"):

        message = post_page.submit_edit_post()

        assert message == "修改成功", (
            f"岗位修改失败：{message}"
        )

        assert (
            post_page.wait_for_edit_post_dialog_closed()
        )

    # 9. 验证原始岗位编码已不存在
    with allure.step("验证原始岗位编码已失效"):

        assert post_page.find_post_by_code(
            original_code
        ) is None, "修改后旧岗位编码仍然存在"

    # 10. 查询修改后的岗位
    with allure.step("重新查询修改后的岗位"):

        updated_record = (
            post_page.find_post_by_code(
                updated_code
            )
        )

        assert updated_record is not None, (
            "未查询到修改后的岗位"
        )

    # 11. 验证岗位ID不变
    with allure.step("验证修改前后岗位ID保持不变"):

        assert updated_record["post_id"] == post_id, (
            f"岗位ID发生变化，"
            f"原始ID：{post_id}，"
            f"当前ID：{updated_record['post_id']}"
        )

    # 12. 验证列表字段持久化
    with allure.step("验证修改后的列表数据"):

        assert (
            updated_record["post_name"]
            == updated_data["post_name"]
        )

        assert (
            updated_record["post_code"]
            == updated_data["post_code"]
        )

        assert (
            updated_record["post_sort"]
            == str(updated_data["post_sort"])
        )

        assert (
            updated_record["status"]
            == updated_data["status"]
        )

    # 13. 再次打开修改弹窗
    with allure.step("再次打开修改弹窗验证保存结果"):

        post_page.open_edit_post_dialog(
            post_id
        )

        actual_form = post_page.get_post_form_values(
            editing=True
        )

        expected_form = make_expected_post_form(
            updated_data
        )

        assert actual_form == expected_form, (
            f"岗位修改数据未完整保存，"
            f"预期：{expected_form}，"
            f"实际：{actual_form}"
        )

    # 14. 关闭修改弹窗
    with allure.step("关闭修改岗位弹窗"):

        assert post_page.cancel_edit_post()

    print(
        f"\n岗位修改验证成功："
        f"{updated_record}"
    )


@allure_case(
    feature="岗位管理模块",
    story="岗位修改",
    title="取消岗位修改后原始数据保持不变"
)
def test_cancel_edit_post(
        post_page,
        edit_post_data
):

    # 1. 获取修改前后的两组测试数据
    original_data = edit_post_data["original"]

    updated_data = edit_post_data["updated"]

    original_code = original_data["post_code"]

    updated_code = updated_data["post_code"]

    # 2. 创建原始测试岗位
    with allure.step("创建原始测试岗位"):

        message = post_page.add_post(
            original_data
        )

        assert message == "新增成功", (
            f"原始岗位创建失败：{message}"
        )

        assert (
            post_page.wait_for_add_post_dialog_closed()
        )

    # 3. 查询原始岗位并保存列表数据快照
    with allure.step("查询原始岗位并保存数据快照"):

        original_record = (
            post_page.find_post_by_code(
                original_code
            )
        )

        assert original_record is not None, (
            "未查询到原始测试岗位"
        )

        assert (
            original_record["post_name"]
            == original_data["post_name"]
        )

        post_id = original_record["post_id"]

        assert post_id.isdigit()
        assert int(post_id) > 0

        # 将岗位ID保存到Fixture上下文
        edit_post_data["post_id"] = post_id

    # 4. 打开修改弹窗
    with allure.step("打开原始岗位修改弹窗"):

        post_page.open_edit_post_dialog(
            post_id
        )

    # 5. 保存并验证原始表单数据
    with allure.step("保存原始岗位表单数据快照"):

        original_form = (
            post_page.get_post_form_values(
                editing=True
            )
        )

        expected_form = make_expected_post_form(
            original_data
        )

        assert original_form == expected_form, (
            f"原始岗位数据回显异常，"
            f"预期：{expected_form}，"
            f"实际：{original_form}"
        )

    # 6. 修改全部岗位字段
    with allure.step("修改岗位名称、编码、排序、状态和备注"):

        post_page.fill_edit_post_form(
            updated_data
        )

    # 7. 验证表单确实发生变化
    with allure.step("验证临时修改后的表单数据"):

        updated_form = (
            post_page.get_post_form_values(
                editing=True
            )
        )

        expected_updated_form = (
            make_expected_post_form(
                updated_data
            )
        )

        assert updated_form == expected_updated_form, (
            f"临时修改数据填写异常：{updated_form}"
        )

        assert updated_form != original_form, (
            "修改前后表单数据没有发生变化"
        )

    # 8. 点击取消按钮，不提交修改
    with allure.step("取消本次岗位修改"):

        assert post_page.cancel_edit_post(), (
            "取消修改后弹窗未正常关闭"
        )

    # 9. 验证修改后的新编码不存在
    with allure.step("验证临时修改数据未被保存"):

        unexpected_record = (
            post_page.find_post_by_code(
                updated_code
            )
        )

        assert unexpected_record is None, (
            f"取消修改后仍然查询到新编码："
            f"{unexpected_record}"
        )

    # 10. 重新查询原始岗位
    with allure.step("重新查询原始岗位"):

        current_record = (
            post_page.find_post_by_code(
                original_code
            )
        )

        assert current_record is not None, (
            "取消修改后原始岗位意外消失"
        )

    # 11. 验证原始岗位ID及列表数据保持不变
    with allure.step("验证原始岗位列表数据未发生变化"):

        assert current_record["post_id"] == post_id, (
            "取消修改后岗位ID发生变化"
        )

        assert current_record == original_record, (
            f"取消修改后原始岗位数据发生变化，"
            f"原始数据：{original_record}，"
            f"当前数据：{current_record}"
        )

    # 12. 再次打开修改弹窗
    with allure.step("再次打开修改弹窗验证持久化数据"):

        post_page.open_edit_post_dialog(
            post_id
        )

        current_form = (
            post_page.get_post_form_values(
                editing=True
            )
        )

        assert current_form == original_form, (
            f"取消修改后原始表单数据发生变化，"
            f"原始数据：{original_form}，"
            f"当前数据：{current_form}"
        )

    # 13. 关闭修改弹窗
    with allure.step("关闭修改岗位弹窗"):

        assert post_page.cancel_edit_post()

    print(
        f"\n取消岗位修改验证成功："
        f"{current_record}"
    )



@allure_case(
    feature="岗位管理模块",
    story="岗位删除",
    title="独立删除岗位并验证数据隔离"
)
def test_delete_post_success(
        post_page,
        auto_post_data
):

    # 1. 获取唯一测试数据
    post_data = auto_post_data

    post_name = post_data["post_name"]
    post_code = post_data["post_code"]

    # 2. 获取一个已有岗位作为对照数据
    with allure.step("获取非目标岗位作为对照数据"):

        # Fixture准备数据后，当前列表为空，
        # 先重置查询条件，恢复初始列表
        post_page.reset_search()

        baseline_records = (
            post_page.wait_for_post_records()
        )

        control_record = next(
            (
                record
                for record in baseline_records
                if record["post_code"].isalnum()
                and not record["post_code"].startswith(
                    "autopost"
                )
            ),
            None
        )

        assert control_record is not None, (
            "未找到适合作为对照数据的基础岗位"
        )

        control_code = control_record["post_code"]

    # 3. 创建本次需要删除的测试岗位
    with allure.step("创建待删除的测试岗位"):

        message = post_page.add_post(
            post_data
        )

        assert message == "新增成功", (
            f"测试岗位创建失败：{message}"
        )

        assert (
            post_page.wait_for_add_post_dialog_closed()
        )

    # 4. 精确查询待删除岗位
    with allure.step("查询并核对待删除岗位身份"):

        target_record = (
            post_page.find_post_by_code(
                post_code
            )
        )

        assert target_record is not None, (
            "未查询到待删除的测试岗位"
        )

        assert target_record["post_name"] == post_name

        assert target_record["post_code"] == post_code

        post_id = target_record["post_id"]

        assert post_id.isdigit()
        assert int(post_id) > 0

        # 确保待删除岗位不是对照岗位
        assert post_id != control_record["post_id"]

    # 5. 执行删除操作
    with allure.step(f"删除指定测试岗位，ID={post_id}"):

        message = post_page.delete_post_by_id(
            post_id
        )

    # 6. 验证删除成功提示
    with allure.step("验证岗位删除成功提示"):

        assert message == "删除成功", (
            f"岗位删除失败，实际提示：{message}"
        )

    # 7. 刷新页面并重新查询已删除岗位
    with allure.step("验证目标岗位已被删除"):

        remaining_record = (
            post_page.find_post_by_code(
                post_code
            )
        )

        assert remaining_record is None, (
            f"删除后仍然查询到目标岗位："
            f"{remaining_record}"
        )

    # 8. 重新查询非目标岗位
    with allure.step("验证其他岗位未受到删除操作影响"):

        current_control_record = (
            post_page.find_post_by_code(
                control_code
            )
        )

        assert current_control_record is not None, (
            "非目标岗位意外消失"
        )

        assert (
            current_control_record == control_record
        ), (
            f"非目标岗位数据发生变化，"
            f"原始数据：{control_record}，"
            f"当前数据：{current_control_record}"
        )

    print(
        f"\n岗位删除验证成功："
        f"{post_name}，ID={post_id}"
    )

    print(
        f"对照岗位未受影响："
        f"{control_record['post_name']}"
    )



@allure_case(
    feature="岗位管理模块",
    story="岗位删除",
    title="批量删除岗位并验证选中状态与数据隔离"
)
def test_batch_delete_posts(
        post_page,
        batch_post_data
):

    # 1. 获取批量测试数据
    posts = batch_post_data["posts"]

    batch_keyword = batch_post_data["keyword"]

    # 保存创建后的岗位记录
    created_records = []

    # 2. 创建三个测试岗位
    with allure.step("创建三个独立测试岗位"):

        for post_data in posts:

            message = post_page.add_post(
                post_data
            )

            assert message == "新增成功", (
                f"批量测试岗位创建失败："
                f"{post_data['post_name']}，"
                f"消息：{message}"
            )

            assert (
                post_page.wait_for_add_post_dialog_closed()
            )

            # 精确查询并确认岗位身份
            record = post_page.find_post_by_code(
                post_data["post_code"]
            )

            assert record is not None

            assert (
                record["post_name"]
                == post_data["post_name"]
            )

            assert (
                record["post_code"]
                == post_data["post_code"]
            )

            assert record["post_id"].isdigit()
            assert int(record["post_id"]) > 0

            created_records.append(record)

    # 3. 确定待删除岗位及对照岗位
    with allure.step("确定批量删除范围"):

        target_records = created_records[:2]

        control_record = created_records[2]

        target_ids = {
            record["post_id"]
            for record in target_records
        }

        control_id = control_record["post_id"]

        assert len(target_ids) == 2

        assert control_id not in target_ids

        all_expected_ids = (
            target_ids | {control_id}
        )

    # 4. 建立可靠的空列表查询基准
    with allure.step("建立无数据查询基准"):

        missing_code = make_missing_post_keyword()

        assert post_page.find_post_by_code(
            missing_code
        ) is None

        assert post_page.wait_for_empty_result()

    # 5. 查询具有共同编码前缀的岗位
    with allure.step("同时查询三个测试岗位"):

        post_page.search_posts(
            post_code=batch_keyword
        )

        records = post_page.wait_for_post_records()

        actual_ids = {
            record["post_id"]
            for record in records
        }

        assert len(records) == 3, (
            f"批量岗位查询数量异常：{records}"
        )

        assert actual_ids == all_expected_ids, (
            f"批量查询岗位ID不一致，"
            f"预期：{all_expected_ids}，"
            f"实际：{actual_ids}"
        )

        # 进一步核对全部岗位身份及列表数据
        assert {
            record["post_id"]: record
            for record in records
        } == {
            record["post_id"]: record
            for record in created_records
        }

    # 6. 验证未选择岗位时的按钮状态
    with allure.step("验证未选中岗位时按钮禁用"):

        assert post_page.wait_for_batch_selection(
            set()
        )

    # 7. 选中第一个目标岗位
    first_id = target_records[0]["post_id"]

    second_id = target_records[1]["post_id"]

    with allure.step("选中一个岗位并验证按钮状态"):

        assert post_page.set_post_selected(
            first_id
        )

        assert post_page.wait_for_batch_selection(
            {first_id}
        )

    # 8. 选中第二个目标岗位
    with allure.step("选中第二个岗位并验证按钮状态"):

        assert post_page.set_post_selected(
            second_id
        )

        assert post_page.wait_for_batch_selection(
            target_ids
        )

    # 9. 验证取消单条选择后的按钮联动
    with allure.step("取消第二个岗位的选中状态"):

        assert post_page.set_post_selected(
            second_id,
            selected=False
        )

        assert post_page.wait_for_batch_selection(
            {first_id}
        )

    # 10. 重新选中第二个岗位
    with allure.step("重新选中第二个岗位"):

        assert post_page.set_post_selected(
            second_id
        )

        assert post_page.wait_for_batch_selection(
            target_ids
        )

        actual_selected_ids = (
            post_page.get_selected_post_ids()
        )

        assert control_id not in actual_selected_ids

    # 11. 执行批量删除
    with allure.step("批量删除两个选中的测试岗位"):

        message = post_page.delete_selected_posts(
            target_ids
        )

        assert message == "删除成功", (
            f"批量删除失败，实际提示：{message}"
        )

    # 12. 逐个查询并验证两个目标岗位已删除
    with allure.step("验证全部目标岗位已被删除"):

        for record in target_records:

            remaining_record = (
                post_page.find_post_by_code(
                    record["post_code"]
                )
            )

            assert remaining_record is None, (
                f"批量删除后目标岗位仍然存在："
                f"{remaining_record}"
            )

    # 13. 验证未选中的对照岗位仍然存在
    with allure.step("验证未选中的岗位未受到影响"):

        current_control_record = (
            post_page.find_post_by_code(
                control_record["post_code"]
            )
        )

        assert current_control_record is not None, (
            "未选中的对照岗位被意外删除"
        )

        assert (
            current_control_record == control_record
        ), (
            f"对照岗位数据发生变化，"
            f"原始数据：{control_record}，"
            f"当前数据：{current_control_record}"
        )

    print(
        f"\n批量删除岗位验证成功，"
        f"已删除ID：{target_ids}"
    )

    print(
        f"未选中的对照岗位保持不变，"
        f"ID={control_id}"
    )
