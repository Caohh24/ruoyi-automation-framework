
import allure
import pytest

from api.post_api import PostApi
from factories.api_post_factory import ApiPostFactory

@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("岗位查询")
def test_api_post_list_success(user_api):

    # 1. 创建共享管理员 Session 的 PostApi
    post_api = PostApi(
        session=user_api.session
    )

    # 2. 查询岗位列表
    with allure.step("1. 查询岗位列表"):

        response = post_api.get_post_list(
            params={
                "pageNum": 1,
                "pageSize": 10
            }
        )

        response.raise_for_status()
        result = response.json()

    # 3. 验证业务响应
    with allure.step("2. 验证岗位列表响应"):

        assert result.get("code") == 200, (
            f"查询岗位列表失败：{result}"
        )

        assert isinstance(result.get("rows"), list), (
            "岗位列表 rows 应该是列表"
        )

        assert isinstance(result.get("total"), int), (
            "岗位列表 total 应该是整数"
        )

        assert result.get("total") > 0, (
            "当前测试环境没有可供查询的岗位基础数据"
        )

        # 验证岗位基本字段
        first_post = result["rows"][0]

        required_fields = [
            "postId",
            "postCode",
            "postName",
            "postSort",
            "status"
        ]

        for field in required_fields:
            assert field in first_post, (
                f"岗位数据缺少字段：{field}"
            )


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "search_field",
    ["postName", "postCode"],
    ids=[
        "search_by_post_name",
        "search_by_post_code"
    ]
)
@allure.feature("岗位管理接口")
@allure.story("岗位条件查询")
def test_api_post_search(user_api, search_field):

    post_api = PostApi(
        session=user_api.session
    )

    # 1. 先获取已有岗位数据
    with allure.step("1. 获取岗位基础数据"):

        response = post_api.get_post_list(
            params={
                "pageNum": 1,
                "pageSize": 100
            }
        )

        response.raise_for_status()
        result = response.json()

        assert result.get("code") == 200

        posts = result.get("rows", [])

        assert posts, "没有可用于条件查询的岗位数据"

    # 2. 动态获取查询条件
    with allure.step(f"2. 获取查询字段：{search_field}"):

        target_post = next(
            (
                post for post in posts
                if post.get(search_field)
            ),
            None
        )

        assert target_post is not None, (
            f"岗位数据中不存在有效字段：{search_field}"
        )

        search_value = target_post[search_field]

    # 3. 根据岗位名称或岗位编码查询
    with allure.step(f"3. 根据 {search_field} 查询岗位"):

        response = post_api.get_post_list(
            params={
                "pageNum": 1,
                "pageSize": 100,
                search_field: search_value
            }
        )

        response.raise_for_status()
        result = response.json()

    # 4. 验证筛选结果
    with allure.step("4. 验证查询结果"):

        assert result.get("code") == 200, (
            f"岗位条件查询失败：{result}"
        )

        rows = result.get("rows", [])

        assert isinstance(rows, list)

        assert rows, (
            f"使用 {search_field}={search_value} 查询不到岗位"
        )

        # 验证原始目标岗位出现在查询结果中
        matched_posts = [
            post for post in rows
            if post.get("postId") == target_post["postId"]
        ]

        assert matched_posts, (
            f"查询结果中没有找到目标岗位：{target_post}"
        )

        # 验证返回数据确实符合筛选条件
        for post in rows:

            assert search_value in str(
                post.get(search_field, "")
            ), (
                f"查询结果包含不符合条件的岗位：{post}"
            )


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("岗位详情")
def test_api_post_detail(user_api):

    post_api = PostApi(
        session=user_api.session
    )

    # 1. 获取岗位列表
    with allure.step("1. 获取岗位列表"):

        response = post_api.get_post_list(
            params={
                "pageNum": 1,
                "pageSize": 10
            }
        )

        response.raise_for_status()
        result = response.json()

        assert result.get("code") == 200

        posts = result.get("rows", [])

        assert posts, "没有岗位数据，无法验证详情"

    # 2. 获取一个真实岗位的 ID
    target_post = posts[0]
    post_id = target_post["postId"]

    # 3. 根据 ID 查询岗位详情
    with allure.step(f"2. 查询岗位详情，ID：{post_id}"):

        response = post_api.get_post_detail(post_id)

        response.raise_for_status()
        result = response.json()

    # 4. 验证详情数据
    with allure.step("3. 验证岗位详情与列表数据一致"):

        assert result.get("code") == 200, (
            f"岗位详情查询失败：{result}"
        )

        detail = result.get("data")

        assert isinstance(detail, dict), (
            f"岗位详情 data 应该是字典：{result}"
        )

        assert detail.get("postId") == post_id

        assert detail.get("postName") == target_post.get(
            "postName"
        )

        assert detail.get("postCode") == target_post.get(
            "postCode"
        )

        assert detail.get("status") == target_post.get(
            "status"
        )


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("新增岗位")
def test_api_add_post_success(
    post_api,
    api_post_data
):

    # 1. 获取 Fixture 创建的岗位
    post_data = api_post_data

    # 2. 验证新增岗位的基本信息
    with allure.step("1. 验证新增岗位数据"):

        assert post_data["postId"]
        assert post_data["postCode"]
        assert post_data["postName"]

        assert post_data["postSort"] == 1
        assert post_data["status"] == "0"

    # 3. 根据岗位 ID 查询详情
    with allure.step("2. 查询新增岗位详情"):

        response = post_api.get_post_detail(
            post_data["postId"]
        )

        response.raise_for_status()
        result = response.json()

        assert result.get("code") == 200, (
            f"查询新增岗位详情失败：{result}"
        )

        detail = result.get("data")

    # 4. 验证数据库保存的数据
    with allure.step("3. 验证岗位数据持久化"):

        assert detail["postId"] == post_data["postId"]

        assert detail["postCode"] == post_data["postCode"]

        assert detail["postName"] == post_data["postName"]

        assert detail["postSort"] == post_data["postSort"]

        assert detail["status"] == post_data["status"]

    print(
        "\n新增岗位成功：",
        post_data["postName"]
    )


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "field, invalid_value, expected_message",
    [
        (
            "postName",
            "",
            "岗位名称不能为空"
        ),
        (
            "postCode",
            "",
            "岗位编码不能为空"
        ),
        (
            "postSort",
            None,
            "显示顺序不能为空"
        )
    ],
    ids=[
        "post_name_empty",
        "post_code_empty",
        "post_sort_null"
    ]
)
@allure.feature("岗位管理接口")
@allure.story("新增岗位字段校验")
@allure.title("新增岗位字段校验：{field}")
def test_api_add_post_field_validation(
    post_api,
    field,
    invalid_value,
    expected_message
):

    # 1. 生成一份完整的合法岗位数据
    post_data = ApiPostFactory.build()

    # 2. 将指定字段修改为异常值
    post_data[field] = invalid_value

    # 3. 发送新增岗位请求
    with allure.step(f"提交异常岗位数据：{field}"):

        response = post_api.add_post(post_data)

        # 注意：这里不调用 raise_for_status()
        # 因为我们需要检查后端实际返回的业务错误信息
        result = response.json()

    # 4. 验证后端拒绝新增
    with allure.step("验证字段校验失败"):

        assert result.get("code") != 200, (
            f"{field} 异常时不应该新增成功：{result}"
        )

        assert expected_message in result.get("msg", ""), (
            f"字段错误提示不符合预期：{result}"
        )

    # 5. 验证异常请求没有产生岗位记录
    with allure.step("验证数据库没有新增异常岗位"):

        # postCode 为空时，使用唯一岗位名称查询
        # 其他情况使用唯一岗位编码查询
        search_field = (
            "postName" if field == "postCode"
            else "postCode"
        )

        search_value = post_data[search_field]

        response = post_api.get_post_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                search_field: search_value
            }
        )

        response.raise_for_status()
        query_result = response.json()

        assert query_result.get("code") == 200

        matched_posts = [
            post for post in query_result.get("rows", [])
            if post.get(search_field) == search_value
        ]

        assert not matched_posts, (
            f"异常岗位数据不应该保存到数据库：{matched_posts}"
        )

    print(
        f"\n字段校验通过：{field}，"
        f"后端提示：{expected_message}"
    )


def _get_exact_post_matches(post_api, field, value):
    """根据指定字段查询，并进行精确匹配"""

    response = post_api.get_post_list(
        params={
            "pageNum": 1,
            "pageSize": 10,
            field: value
        }
    )

    response.raise_for_status()
    result = response.json()

    assert result.get("code") == 200, (
        f"查询岗位失败：{result}"
    )

    return [
        post for post in result.get("rows", [])
        if post.get(field) == value
    ]


def _cleanup_unexpected_duplicate_posts(
    post_api,
    field,
    value,
    original_post_id
):
    """如果重复数据意外新增，清理本次产生的额外记录"""

    matched_posts = _get_exact_post_matches(
        post_api,
        field,
        value
    )

    for post in matched_posts:

        if post.get("postId") != original_post_id:

            response = post_api.delete_post(
                post["postId"]
            )

            response.raise_for_status()
            result = response.json()

            assert result.get("code") == 200, (
                f"意外新增的重复岗位清理失败：{result}"
            )


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "duplicate_field, expected_message",
    [
        (
            "postName",
            "岗位名称已存在"
        ),
        (
            "postCode",
            "岗位编码已存在"
        )
    ],
    ids=[
        "duplicate_post_name",
        "duplicate_post_code"
    ]
)
@allure.feature("岗位管理接口")
@allure.story("岗位唯一性校验")
@allure.title("新增岗位重复字段校验：{duplicate_field}")
def test_api_add_post_duplicate_value(
    post_api,
    api_post_data,
    duplicate_field,
    expected_message
):

    # 1. 获取已经创建的原始岗位
    original_post = api_post_data

    # 2. 生成一份新的岗位数据
    duplicate_data = ApiPostFactory.build()

    # 3. 将指定字段修改为已有岗位的值
    duplicate_data[duplicate_field] = (
        original_post[duplicate_field]
    )

    # 4. 尝试新增重复岗位
    with allure.step(
        f"提交重复字段：{duplicate_field}"
    ):

        response = post_api.add_post(
            duplicate_data
        )

    try:

        result = response.json()

        # 5. 验证后端拒绝新增
        with allure.step("验证唯一性校验结果"):

            assert response.status_code == 200

            assert result.get("code") == 500, (
                f"重复岗位不应该新增成功：{result}"
            )

            assert expected_message in result.get("msg", ""), (
                f"错误提示不符合预期：{result}"
            )

        # 6. 验证数据库中仍然只有原始岗位
        with allure.step("验证数据库没有产生重复记录"):

            matched_posts = _get_exact_post_matches(
                post_api,
                duplicate_field,
                original_post[duplicate_field]
            )

            assert len(matched_posts) == 1, (
                f"岗位出现重复记录：{matched_posts}"
            )

            assert (
                matched_posts[0]["postId"]
                == original_post["postId"]
            )

    finally:

        # 7. 清理可能意外新增的重复岗位
        _cleanup_unexpected_duplicate_posts(
            post_api,
            duplicate_field,
            original_post[duplicate_field],
            original_post["postId"]
        )


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("岗位唯一性校验")
@allure.title("新增岗位名称和编码同时重复")
def test_api_add_post_name_and_code_both_duplicate(
    post_api,
    api_post_data
):

    # 1. 获取原始岗位
    original_post = api_post_data

    # 2. 创建新的岗位数据
    duplicate_data = ApiPostFactory.build()

    # 3. 同时设置重复名称和重复编码
    duplicate_data["postName"] = (
        original_post["postName"]
    )

    duplicate_data["postCode"] = (
        original_post["postCode"]
    )

    # 4. 提交新增请求
    with allure.step("提交名称和编码同时重复的岗位"):

        response = post_api.add_post(
            duplicate_data
        )

        result = response.json()

    try:

        # 5. 验证优先返回名称重复
        with allure.step("验证后端校验顺序"):

            assert response.status_code == 200

            assert result.get("code") == 500, (
                f"重复岗位不应该新增成功：{result}"
            )

            assert "岗位名称已存在" in result.get("msg", ""), (
                f"预期优先提示岗位名称重复：{result}"
            )

            assert "岗位编码已存在" not in result.get("msg", "")

        # 6. 验证原始岗位仍然存在
        with allure.step("验证原始岗位没有受到影响"):

            name_matches = _get_exact_post_matches(
                post_api,
                "postName",
                original_post["postName"]
            )

            code_matches = _get_exact_post_matches(
                post_api,
                "postCode",
                original_post["postCode"]
            )

            assert len(name_matches) == 1
            assert len(code_matches) == 1

            assert (
                name_matches[0]["postId"]
                == original_post["postId"]
            )

            assert (
                code_matches[0]["postId"]
                == original_post["postId"]
            )

    finally:

        # 7. 防止后端异常放行后产生脏数据
        _cleanup_unexpected_duplicate_posts(
            post_api,
            "postName",
            original_post["postName"],
            original_post["postId"]
        )

        _cleanup_unexpected_duplicate_posts(
            post_api,
            "postCode",
            original_post["postCode"],
            original_post["postId"]
        )
