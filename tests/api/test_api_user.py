
import allure
import pytest


@pytest.mark.api
@pytest.mark.regression
def test_api_get_user_list(user_api):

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
