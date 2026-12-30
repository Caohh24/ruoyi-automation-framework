import uuid
import allure
import pytest


@pytest.mark.api
@pytest.mark.regression
@allure.feature("用户管理接口")
class TestApiUserQuery:

    def test_api_get_user_list(self,user_api):
        with allure.step("调用用户列表查询接口"):
            response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 10
                }
            )

        with allure.step("验证 HTTP 状态码"):
            response.raise_for_status()

            assert response.status_code == 200

        with allure.step("验证业务响应"):
            result = response.json()

            assert result.get("code") == 200, (
                f"用户查询失败：{result.get('msg')}"
            )

        with allure.step("验证用户列表数据结构"):
            assert isinstance(result.get("rows"), list)

            assert isinstance(result.get("total"), int)

        with allure.step("验证分页数据"):
            assert len(result["rows"]) <= 10


    @allure.story("用户名精确查询")
    def test_api_search_user_exact(
        self, user_api, api_user_data
    ):
        username = api_user_data["userName"]

        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "userName": username
            }
        )

        response.raise_for_status()
        result = response.json()

        assert result["code"] == 200

        matched_users = [
            user for user in result["rows"]
            if user["userName"] == username
        ]

        assert len(matched_users) == 1

    @allure.story("用户名模糊查询")
    def test_api_search_user_fuzzy(
        self, user_api, api_user_data
    ):
        username = api_user_data["userName"]

        # 取用户名中的部分内容进行模糊查询
        keyword = username[4:10]

        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "userName": keyword
            }
        )

        response.raise_for_status()
        result = response.json()

        assert result["code"] == 200

        matched_users = [
            user for user in result["rows"]
            if user["userName"] == username
        ]

        assert len(matched_users) == 1

    @allure.story("多条件组合查询")
    def test_api_search_user_multiple_conditions(
        self, user_api, api_user_data
    ):
        username = api_user_data["userName"]

        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "userName": username,
                "status": "0",
                "deptId": api_user_data["deptId"]
            }
        )

        response.raise_for_status()
        result = response.json()

        assert result["code"] == 200

        matched_users = [
            user for user in result["rows"]
            if (
                user["userName"] == username
                and str(user["status"]) == "0"
                and user["deptId"] == api_user_data["deptId"]
            )
        ]

        assert len(matched_users) == 1

    @allure.story("查询不存在的用户")
    def test_api_search_user_not_exist(
        self, user_api
    ):
        username = f"not_exist_{uuid.uuid4().hex}"

        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 10,
                "userName": username
            }
        )

        response.raise_for_status()
        result = response.json()

        assert result["code"] == 200
        assert result["rows"] == []
        assert result["total"] == 0

    @allure.story("用户列表分页查询")
    def test_api_user_list_pagination(
        self, user_api, api_user_data
    ):
        username = api_user_data["userName"]

        response = user_api.get_user_list(
            params={
                "pageNum": 1,
                "pageSize": 1,
                "userName": username
            }
        )

        response.raise_for_status()
        result = response.json()

        assert result["code"] == 200
        assert isinstance(result["rows"], list)
        assert isinstance(result["total"], int)

        # 每页最多返回一条记录
        assert len(result["rows"]) <= 1

        # 当前测试用户应该存在
        assert result["total"] == 1
        assert len(result["rows"]) == 1
        assert result["rows"][0]["userName"] == username
