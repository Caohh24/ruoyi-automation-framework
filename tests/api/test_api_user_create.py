import pytest
import allure
from uuid import uuid4
from factories.api_user_factory import ApiUserFactory

@pytest.mark.api
@pytest.mark.regression
@allure.feature("用户管理接口")
class TestApiUserCreate:

    @allure.story("新增用户")
    def test_api_add_user(self, api_user_data):

        with allure.step("验证新增用户数据"):
            assert api_user_data["userId"]
            assert api_user_data["userName"]
            assert api_user_data["nickName"]

        print("新增用户成功：", api_user_data["userName"])
        print("用户ID：", api_user_data["userId"])

        with allure.step("验证用户关联信息"):
            assert api_user_data["deptId"] == 103
            assert api_user_data["postIds"] == [2]
            assert api_user_data["roleIds"] == [2]


    @allure.story("新增用户")
    @allure.title("重复用户名新增失败")

    def test_api_add_duplicate_username(
        self,
        user_api,
        api_user_data
    ):
        # 1. 获取已经创建成功的用户数据
        user_data = api_user_data

        # 2. 复制数据，去掉数据库生成的 userId
        duplicate_data = user_data.copy()
        duplicate_data.pop("userId", None)

        # 3. 使用相同用户名再次调用新增接口
        with allure.step("使用重复用户名新增用户"):
            response = user_api.add_user(duplicate_data)

            response.raise_for_status()

            result = response.json()

            # 验证业务层拒绝重复新增
            assert result.get("code") != 200, (
                f"重复用户名竟然新增成功：{result}"
            )

            assert result.get("msg"), (
                "新增失败，但没有返回业务错误信息"
            )

        # 4. 查询原有用户详情
        with allure.step("验证原有用户仍然存在"):
            detail_response = user_api.get_user_detail(
                user_data["userId"]
            )

            detail_response.raise_for_status()

            detail_result = detail_response.json()

            assert detail_result.get("code") == 200

            actual_user = detail_result["data"]

        # 5. 验证原有数据没有被修改
        with allure.step("验证原有用户数据未被破坏"):
            assert actual_user["userName"] == user_data["userName"]

            assert actual_user["nickName"] == user_data["nickName"]

        print("重复用户名测试通过")
        print("业务错误信息：", result.get("msg"))


    @pytest.mark.parametrize(
        "case_name, username, remove_username",
        [
            ("用户名为空字符串", "", False),
            ("缺少用户名字段", None, True),
        ],
        ids=["username_empty", "username_missing"]
    )
    @allure.story("新增用户异常测试")
    @allure.title("新增用户必填字段异常校验")
    def test_api_add_user_invalid_username(
        self,
        user_api,
        case_name,
        username,
        remove_username
    ):
        # 1. 使用数据工厂生成基础请求数据
        user_data = ApiUserFactory.build()

        # 2. 构造异常用户名
        if remove_username:
            user_data.pop("userName")
        else:
            user_data["userName"] = username

        # 3. 发送新增请求
        with allure.step(f"执行异常场景：{case_name}"):
            response = user_api.add_user(user_data)

        # 4. 验证接口拒绝异常请求
        with allure.step("验证新增请求被拒绝"):

            # HTTP 4xx 表示请求在 HTTP 层被拒绝
            if 400 <= response.status_code < 500:
                print(
                    f"{case_name}：HTTP 请求被拒绝，"
                    f"状态码：{response.status_code}"
                )

            else:
                # HTTP 200 不代表业务一定成功
                assert response.status_code == 200, (
                    f"出现非预期 HTTP 状态码："
                    f"{response.status_code}"
                )

                result = response.json()

                assert result.get("code") != 200, (
                    f"{case_name}，接口竟然新增成功：{result}"
                )

                print(
                    f"{case_name}，"
                    f"业务拒绝信息：{result.get('msg')}"
                )



    @pytest.mark.parametrize(
        "case_name, field, value, expected_msg",
        [
            (
                "用户名超长",
                "userName",
                "u" * 31,
                "用户账号长度不能超过30个字符"
            ),
            (
                "昵称超长",
                "nickName",
                "n" * 31,
                "用户昵称长度不能超过30个字符"
            ),
            (
                "邮箱格式错误",
                "email",
                "abc123",
                "邮箱格式不正确"
            ),
            (
                "邮箱超长",
                "email",
                "a" * 39 + "@example.com",
                "邮箱长度不能超过50个字符"
            ),
            (
                "手机号超长",
                "phonenumber",
                "1" * 12,
                "手机号码长度不能超过11个字符"
            ),
        ],
        ids=[
            "username_too_long",
            "nickname_too_long",
            "email_invalid",
            "email_too_long",
            "phone_too_long",
        ]
    )
    @allure.story("新增用户字段校验")
    @allure.title("新增用户字段长度及格式校验")
    def test_api_add_user_field_validation(
        self,
        user_api,
        case_name,
        field,
        value,
        expected_msg
    ):
        # 1. 生成一份正常的基础用户数据
        user_data = ApiUserFactory.build()

        # 2. 只修改本次需要测试的字段
        user_data[field] = value

        # 3. 发送新增请求
        with allure.step(f"执行异常场景：{case_name}"):
            response = user_api.add_user(user_data)

            response.raise_for_status()

            result = response.json()

        # 4. 验证业务拒绝结果
        with allure.step("验证后端字段校验结果"):
            assert result.get("code") != 200, (
                f"{case_name}：异常数据竟然新增成功，"
                f"响应：{result}"
            )

            actual_msg = result.get("msg", "")

            assert expected_msg in actual_msg, (
                f"{case_name}：错误提示不符合预期。\n"
                f"预期包含：{expected_msg}\n"
                f"实际返回：{actual_msg}"
            )

        print(
            f"{case_name}测试通过，"
            f"后端提示：{actual_msg}"
        )


    @pytest.mark.parametrize(
        "field, case_name, expected_msg",
        [
            (
                "phonenumber",
                "重复手机号",
                "手机号码已存在"
            ),
            (
                "email",
                "重复邮箱",
                "邮箱账号已存在"
            ),
        ],
        ids=["duplicate_phone", "duplicate_email"]
    )
    @allure.story("新增用户唯一性校验")
    @allure.title("新增用户手机号和邮箱重复校验")
    def test_api_add_user_duplicate_contact(
        self,
        user_api,
        api_user_data,
        field,
        case_name,
        expected_msg
    ):
        # 1. 获取 Fixture 创建的用户 A
        original_user = api_user_data

        # 2. 为用户 A 生成唯一手机号和邮箱
        suffix = uuid4().hex[:8]

        original_user["phonenumber"] = (
            "1" + str(uuid4().int)[:10]
        )
        original_user["email"] = (
            f"api_{suffix}@example.com"
        )

        # 3. 更新用户 A，保存联系方式
        with allure.step("设置用户 A 的联系方式"):
            update_response = user_api.update_user(
                original_user.copy()
            )

            update_response.raise_for_status()

            update_result = update_response.json()

            assert update_result.get("code") == 200, (
                f"用户 A 联系方式设置失败：{update_result}"
            )

        # 4. 创建用户 B 的数据
        duplicate_user = ApiUserFactory.build()

        # 5. 让用户 B 复用用户 A 的其中一个联系方式
        duplicate_user[field] = original_user[field]

        # 6. 发送新增请求
        with allure.step(f"执行{case_name}测试"):
            response = user_api.add_user(duplicate_user)

            response.raise_for_status()

            result = response.json()

        # 7. 验证唯一性校验结果
        with allure.step("验证后端拒绝重复联系方式"):
            assert result.get("code") != 200, (
                f"{case_name}校验失败，"
                f"接口竟然允许重复新增：{result}"
            )

            actual_msg = result.get("msg", "")

            assert expected_msg in actual_msg, (
                f"{case_name}提示不符合预期。\n"
                f"预期：{expected_msg}\n"
                f"实际：{actual_msg}"
            )

        print(f"{case_name}测试通过：{actual_msg}")
