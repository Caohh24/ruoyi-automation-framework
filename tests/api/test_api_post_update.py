
import allure
import pytest

from factories.api_post_factory import ApiPostFactory


def _get_post_snapshot(post_api, post_id):
    """获取岗位当前的核心业务字段"""

    response = post_api.get_post_detail(post_id)

    assert response.status_code == 200

    result = response.json()

    assert result.get("code") == 200, (
        f"查询岗位详情失败：{result}"
    )

    detail = result.get("data")

    assert isinstance(detail, dict), (
        f"岗位详情不存在：{result}"
    )

    fields = [
        "postId",
        "postName",
        "postCode",
        "postSort",
        "status",
        "remark"
    ]

    return {
        field: detail[field]
        for field in fields
    }


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("修改岗位")
@allure.title("正常修改岗位名称和备注")
def test_api_update_post_success(
    post_api,
    api_post_data
):

    post_id = api_post_data["postId"]

    # 1. 获取修改前的岗位快照
    with allure.step("获取原始岗位信息"):

        original = _get_post_snapshot(
            post_api,
            post_id
        )

    # 2. 构造修改请求
    update_data = original.copy()

    update_data["postName"] = (
        ApiPostFactory.build()["postName"]
    )

    update_data["remark"] = "API修改后的岗位备注"

    # 3. 执行修改
    with allure.step("修改岗位名称和备注"):

        response = post_api.update_post(
            update_data
        )

        assert response.status_code == 200

        result = response.json()

        assert result.get("code") == 200, (
            f"修改岗位失败：{result}"
        )

    # 4. 查询修改后的数据
    with allure.step("验证修改后的岗位信息"):

        actual = _get_post_snapshot(
            post_api,
            post_id
        )

        assert actual == update_data, (
            f"修改结果不符合预期：{actual}"
        )

    print("\n原岗位名称：", original["postName"])
    print("新岗位名称：", actual["postName"])


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("修改岗位")
@allure.title("保留原名称和编码修改岗位排序")
def test_api_update_post_keep_unique_fields(
    post_api,
    api_post_data
):

    post_id = api_post_data["postId"]

    # 1. 获取原始岗位信息
    original = _get_post_snapshot(
        post_api,
        post_id
    )

    # 2. 保留名称、编码，只修改排序
    update_data = original.copy()

    update_data["postSort"] = (
        original["postSort"] + 1
    )

    # 3. 提交修改
    with allure.step("保留原名称和编码修改排序"):

        response = post_api.update_post(
            update_data
        )

        assert response.status_code == 200

        result = response.json()

        assert result.get("code") == 200, (
            f"系统可能将岗位自身误判为重复：{result}"
        )

    # 4. 验证修改结果
    with allure.step("验证排序已修改，其他字段不变"):

        actual = _get_post_snapshot(
            post_api,
            post_id
        )

        assert actual == update_data

    print("\n原岗位排序：", original["postSort"])
    print("新岗位排序：", actual["postSort"])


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
        "update_duplicate_name",
        "update_duplicate_code"
    ]
)
@allure.feature("岗位管理接口")
@allure.story("修改岗位唯一性校验")
@allure.title("修改岗位重复字段：{duplicate_field}")
def test_api_update_post_duplicate(
    post_api,
    create_api_post,
    duplicate_field,
    expected_message
):

    # 1. 创建两个独立的岗位
    with allure.step("创建岗位 A 和岗位 B"):

        post_a = create_api_post()
        post_b = create_api_post()

        assert post_a["postId"] != post_b["postId"]

    # 2. 获取两个岗位的原始快照
    original_a = _get_post_snapshot(
        post_api,
        post_a["postId"]
    )

    original_b = _get_post_snapshot(
        post_api,
        post_b["postId"]
    )

    # 3. 构造重复修改请求
    update_data = original_a.copy()

    update_data[duplicate_field] = (
        original_b[duplicate_field]
    )

    # 4. 尝试修改岗位 A
    with allure.step(
        f"将岗位 A 的 {duplicate_field} "
        "修改为岗位 B 的值"
    ):

        response = post_api.update_post(
            update_data
        )

        result = response.json()

    # 5. 验证后端拒绝修改
    with allure.step("验证唯一性校验结果"):

        assert response.status_code == 200

        assert result.get("code") == 500, (
            f"重复修改响应不符合预期：{result}"
        )

        assert expected_message in result.get("msg", ""), (
            f"错误提示不符合预期：{result}"
        )

    # 6. 查询修改失败后的岗位 A
    with allure.step("验证岗位 A 原始信息未改变"):

        actual_a = _get_post_snapshot(
            post_api,
            post_a["postId"]
        )

        assert actual_a == original_a

    # 7. 查询岗位 B
    with allure.step("验证岗位 B 未受到影响"):

        actual_b = _get_post_snapshot(
            post_api,
            post_b["postId"]
        )

        assert actual_b == original_b

    print(
        f"\n重复修改测试通过：{duplicate_field}"
    )
    print("后端提示：", result.get("msg"))


@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("岗位状态管理")
@allure.title("岗位停用与重新启用")
def test_api_update_post_status(
    post_api,
    api_post_data
):

    post_id = api_post_data["postId"]

    # 1. 获取初始岗位状态
    original = _get_post_snapshot(
        post_api,
        post_id
    )

    assert original["status"] == "0"

    # 2. 依次执行停用、重新启用
    for target_status in ["1", "0"]:

        status_name = (
            "停用" if target_status == "1"
            else "启用"
        )

        update_data = original.copy()

        update_data["status"] = target_status

        # 3. 执行状态修改
        with allure.step(f"{status_name}岗位"):

            response = post_api.update_post(
                update_data
            )

            assert response.status_code == 200

            result = response.json()

            assert result.get("code") == 200, (
                f"{status_name}岗位失败：{result}"
            )

        # 4. 查询详情验证状态
        with allure.step(f"验证岗位{status_name}结果"):

            actual = _get_post_snapshot(
                post_api,
                post_id
            )

            assert actual == update_data

        # 5. 验证状态查询条件
        with allure.step(f"按{status_name}状态查询岗位"):

            response = post_api.get_post_list(
                params={
                    "pageNum": 1,
                    "pageSize": 10,
                    "postCode": original["postCode"],
                    "status": target_status
                }
            )

            assert response.status_code == 200

            result = response.json()

            assert result.get("code") == 200

            matched_posts = [
                post for post in result["rows"]
                if post.get("postId") == post_id
            ]

            assert len(matched_posts) == 1

            assert (
                matched_posts[0]["status"]
                == target_status
            )

        print(f"\n岗位{status_name}成功")

    # 6. 确认最终恢复原始业务状态
    final_data = _get_post_snapshot(
        post_api,
        post_id
    )

    assert final_data == original
