import pytest
import allure

from factories.api_post_factory import ApiPostFactory



@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("岗位选择列表")
@allure.title("岗位选择列表包含正常和停用岗位")
def test_api_post_option_list(
    post_api,
    create_api_post
):

    # 1. 创建两个岗位
    with allure.step("创建正常岗位和停用岗位"):

        normal_post = create_api_post()
        disabled_post = create_api_post()

    # 2. 将第二个岗位修改为停用状态
    with allure.step("将第二个岗位设置为停用"):

        update_data = disabled_post.copy()
        update_data["status"] = "1"

        response = post_api.update_post(
            update_data
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

    # 3. 获取岗位选择列表
    with allure.step("调用岗位选择列表接口"):

        response = post_api.get_post_option_list()

        response.raise_for_status()

        result = response.json()

    # 4. 验证响应结构
    with allure.step("验证响应数据结构"):

        assert result.get("code") == 200

        posts = result.get("data")

        assert isinstance(posts, list), (
            f"岗位选择列表应该是列表：{result}"
        )

    # 5. 根据岗位 ID 定位本次创建的岗位
    with allure.step("验证两个岗位都出现在选择列表"):

        post_map = {
            post["postId"]: post
            for post in posts
        }

        assert normal_post["postId"] in post_map

        assert disabled_post["postId"] in post_map

        normal_result = post_map[
            normal_post["postId"]
        ]

        disabled_result = post_map[
            disabled_post["postId"]
        ]

        assert normal_result["status"] == "0"

        assert disabled_result["status"] == "1"

    # 6. 验证岗位基本字段
    with allure.step("验证岗位选择项的基本信息"):

        required_fields = [
            "postId",
            "postCode",
            "postName",
            "postSort",
            "status"
        ]

        for field in required_fields:

            assert field in normal_result

            assert field in disabled_result

    print("\n岗位选择列表测试通过")



@pytest.mark.api
@pytest.mark.regression
@allure.feature("岗位管理接口")
@allure.story("岗位完整业务流程")
@allure.title("岗位新增、查询、修改、删除完整流程")
def test_api_post_crud_workflow(
    post_api,
    create_api_post
):

    # ==================================
    # 第一步：新增岗位
    # ==================================

    with allure.step("1. 新增岗位"):

        post = create_api_post()

        post_id = post["postId"]

        assert post_id

    # ==================================
    # 第二步：查询岗位详情
    # ==================================

    with allure.step("2. 查询新增岗位详情"):

        response = post_api.get_post_detail(
            post_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        detail = result.get("data")

        assert isinstance(detail, dict)

        assert detail["postId"] == post_id

        assert detail["postName"] == post["postName"]

        assert detail["postCode"] == post["postCode"]

    # ==================================
    # 第三步：修改岗位名称和备注
    # ==================================

    with allure.step("3. 修改岗位信息"):

        update_data = post.copy()

        update_data["postName"] = (
            ApiPostFactory.build()["postName"]
        )

        update_data["remark"] = "岗位完整业务流程测试"

        response = post_api.update_post(
            update_data
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

    # ==================================
    # 第四步：通过列表接口验证修改结果
    # ==================================

    with allure.step("4. 查询岗位列表验证修改"):

        response = post_api.get_post_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "postCode": update_data["postCode"]
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        matched_posts = [
            item
            for item in result.get("rows", [])
            if item.get("postId") == post_id
        ]

        assert len(matched_posts) == 1

        assert (
            matched_posts[0]["postName"]
            == update_data["postName"]
        )

    # ==================================
    # 第五步：通过岗位选择接口验证
    # ==================================

    with allure.step("5. 查询岗位选择列表验证修改"):

        response = post_api.get_post_option_list()

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        option_posts = [
            item
            for item in result.get("data", [])
            if item.get("postId") == post_id
        ]

        assert len(option_posts) == 1

        assert (
            option_posts[0]["postName"]
            == update_data["postName"]
        )

    # ==================================
    # 第六步：删除岗位
    # ==================================

    with allure.step("6. 删除测试岗位"):

        response = post_api.delete_post(
            post_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

    # ==================================
    # 第七步：验证岗位已经删除
    # ==================================

    with allure.step("7. 查询详情确认岗位不存在"):

        response = post_api.get_post_detail(
            post_id
        )

        response.raise_for_status()

        result = response.json()

        assert result.get("code") == 200

        assert result.get("data") is None

    print("\n岗位完整 CRUD 业务流程执行成功")
