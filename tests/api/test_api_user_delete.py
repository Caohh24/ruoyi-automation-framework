
import allure
import pytest


@pytest.mark.api
@pytest.mark.regression
@allure.feature("用户管理接口")
class TestApiUserDelete:

    @allure.story("正常删除用户")
    def test_api_delete_user_success(
        self,
        user_api,
        api_user_for_delete
    ):
        user_id = api_user_for_delete["userId"]
        username = api_user_for_delete["userName"]

        # 1. 执行删除
        with allure.step("删除测试用户"):
            response = user_api.delete_user(user_id)

            response.raise_for_status()
            result = response.json()

            assert result.get("code") == 200, (
                f"删除用户失败：{result}"
            )

        # 2. 查询用户列表
        with allure.step("验证用户已经删除"):
            response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 10,
                    "userName": username
                }
            )

            response.raise_for_status()
            result = response.json()

            assert result.get("code") == 200

            matched_users = [
                user for user in result.get("rows", [])
                if user.get("userName") == username
            ]

            assert matched_users == []

    @allure.story("删除不存在的用户")
    def test_api_delete_user_not_exist(self, user_api):

        # 使用远大于正常自增 ID 的测试值
        user_id = 999999999

        with allure.step("删除不存在的用户"):
            response = user_api.delete_user(user_id)

            response.raise_for_status()
            result = response.json()

            assert result.get("code") != 200, (
                f"删除不存在的用户竟然成功：{result}"
            )


    @allure.story("重复删除用户")
    def test_api_delete_user_twice(
        self,
        user_api,
        api_user_for_delete
    ):
        user_id = api_user_for_delete["userId"]
        username = api_user_for_delete["userName"]

        # 1. 第一次删除
        with allure.step("第一次删除用户"):
            first_response = user_api.delete_user(user_id)

            first_response.raise_for_status()
            first_result = first_response.json()

            assert first_result.get("code") == 200, (
                f"第一次删除失败：{first_result}"
            )

        # 2. 第二次删除
        with allure.step("重复删除同一个用户"):
            second_response = user_api.delete_user(user_id)

            second_response.raise_for_status()
            second_result = second_response.json()

            # 根据当前若依实际行为，重复删除仍返回成功
            assert second_result.get("code") == 200, (
                f"重复删除响应不符合当前接口行为："
                f"{second_result}"
            )

        # 3. 验证用户最终仍然不存在
        with allure.step("验证重复删除后的最终数据状态"):
            response = user_api.get_user_list(
                params={
                    "pageNum": 1,
                    "pageSize": 10,
                    "userName": username
                }
            )

            response.raise_for_status()
            result = response.json()

            assert result.get("code") == 200

            remaining_users = [
                user for user in result.get("rows", [])
                if user.get("userName") == username
            ]

            assert remaining_users == [], (
                f"重复删除后用户仍然存在：{remaining_users}"
            )

        print("重复删除测试通过：两次请求均返回成功，用户最终不存在")



    @allure.story("批量删除用户")
    @allure.title("批量删除两个用户")
    def test_api_batch_delete_users(
        self,
        user_api,
        api_users_for_batch_delete
    ):
        # 1. 获取两个测试用户 ID
        user_ids = [
            str(user["userId"])
            for user in api_users_for_batch_delete
        ]

        # 2. 拼接逗号分隔的 ID
        ids = ",".join(user_ids)

        # 3. 调用批量删除接口
        with allure.step("批量删除两个测试用户"):
            response = user_api.delete_user(ids)

            response.raise_for_status()
            result = response.json()

            assert result.get("code") == 200, (
                f"批量删除失败：{result}"
            )

        # 4. 逐个验证用户已经删除
        with allure.step("验证两个用户均已删除"):
            for user in api_users_for_batch_delete:

                response = user_api.get_user_list(
                    params={
                        "pageNum": 1,
                        "pageSize": 10,
                        "userName": user["userName"]
                    }
                )

                response.raise_for_status()
                result = response.json()

                assert result.get("code") == 200

                matched_users = [
                    item for item in result.get("rows", [])
                    if item.get("userName") == user["userName"]
                ]

                assert not matched_users, (
                    f"用户未删除成功：{user['userName']}"
                )

        print("批量删除两个用户成功")
