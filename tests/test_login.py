import pytest
import allure
from urllib.parse import urlsplit
from selenium.webdriver.support import expected_conditions as EC
from config.settings import USERNAME, PASSWORD ,BASE_URL
from pages.home_page import HomePage
from pages.login_page import LoginPage
from utils.yaml_reader import load_yaml
from utils.logger import get_logger

logger = get_logger()
LOGIN_CASES = load_yaml("login_data.yaml")["login_cases"]



pytestmark = [
    pytest.mark.ui,
    pytest.mark.regression
]

@allure.epic("若依后台管理系统")
@allure.feature("登录模块")
@allure.story("正常登录")
@allure.title("TC001：正确账号密码登录成功")
@allure.severity(allure.severity_level.CRITICAL)
def test_login_success(driver):
    """TC001：有效账号和密码能登录成功。"""
    with allure.step("打开若依登录页面"):
        page = LoginPage(driver).open()
    logger.info("TC001：登录页面打开成功")

    with allure.step("输入正确账号密码并提交"):
        page.login(USERNAME, PASSWORD)
    logger.info("TC001：已提交登录表单")

    with allure.step("等待成功进入后台首页"):
        page.wait_for_login_success()
    logger.info(
        "TC001：登录成功，当前URL：%s",
        driver.current_url
    )

    with allure.step("验证当前页面路由"):
        # 获取 History 模式的真实路由路径
        current_path = urlsplit(
            driver.current_url
        ).path.rstrip("/")

    assert "/login" not in current_path, "登录后仍停留在登录页面"

    logger.info("TC001：测试执行通过")

# def test_login_wrong_password(driver):
#     """TC002：正确用户名、错误密码登录失败"""
#     # 1. 打开登录页面
#     page = LoginPage(driver).open()
#     # 2. 输入正确用户名、错误密码
#     wrong_password = "WrongPass_TC002_123!"
#     page.login(USERNAME, wrong_password)
#     # 3. 获取登录失败的错误提示
#     error_message = page.get_error_message()
#     # 4. 验证错误提示与密码错误相关
#     assert "密码" in error_message, (
#         f"错误提示与预期不符：{error_message}"
#     )
#     # 5. 验证仍停留在登录页面
#     current_path = urlsplit(
#         driver.current_url
#     ).path.rstrip("/")
#
#     assert current_path == "/login", (
#         f"错误密码登录后不应离开登录页，"
#         f"实际路径：{current_path}"
#     )
#     # 6. 验证没有生成登录 Token
#     token = driver.get_cookie("Admin-Token")
#
#     assert token is None, (
#         "错误密码登录后不应该生成登录 Token"
#     )

# def test_login_empty_username(driver):
#     """TC003：用户名为空时登录失败"""
#     # 1. 打开登录页面
#     page = LoginPage(driver).open()
#
#     # 2. 用户名为空，密码正确
#     page.login("", PASSWORD)
#
#     # 3. 确认用户名输入框确实为空
#     username_value = driver.find_element(
#         *page.USERNAME
#     ).get_property("value")
#
#     assert username_value == "", "用户名未成功清空"
#
#     # 4. 获取用户名必填提示
#     error_message = page.get_username_error()
#
#     # 5. 断言错误提示正确
#     assert error_message == "请输入您的账号", (
#         f"提示信息与预期不符：{error_message}"
#     )
#
#     # 6. 断言仍然停留在登录页面
#     current_path = urlsplit(
#         driver.current_url
#     ).path.rstrip("/")
#
#     assert current_path == "/login", (
#         f"当前页面路径异常：{current_path}"
#     )
#
#     # 7. 断言不存在登录 Token
#     assert driver.get_cookie("Admin-Token") is None, (
#         "用户名为空时不应获得登录 Token"
#     )


# def test_login_empty_password(driver):
#     """TC004：密码为空时登录失败"""
#     # 1. 打开登录页面
#     page = LoginPage(driver).open()
#
#     # 2. 输入正确用户名，密码为空
#     page.login(USERNAME, "")
#
#     # 3. 确认密码输入框确实为空
#     password_value = driver.find_element(
#         *page.PASSWORD
#     ).get_property("value")
#
#     assert password_value == "", "密码未成功清空"
#
#     # 4. 获取密码必填提示
#     error_message = page.get_password_error()
#
#     # 5. 断言错误提示正确
#     assert error_message == "请输入您的密码", (
#         f"提示信息与预期不符：{error_message}"
#     )
#
#     # 6. 断言仍然停留在登录页面
#     current_path = urlsplit(
#         driver.current_url
#     ).path.rstrip("/")
#
#     assert current_path == "/login", (
#         f"当前页面路径异常：{current_path}"
#     )
#
#     # 7. 断言不存在登录 Token
#     assert driver.get_cookie("Admin-Token") is None, (
#         "密码为空时不应获得登录 Token"
#     )

# @pytest.mark.parametrize(
#     "username,password,error_field,expected_message",
#     [
#         pytest.param(
#             "",
#             PASSWORD,
#             "username",
#             "请输入您的账号",
#             id="TC003_empty_username"
#         ),
#         pytest.param(
#             USERNAME,
#             "",
#             "password",
#             "请输入您的密码",
#             id="TC004_empty_password"
#         ),
#     ]
# )
#
# def test_login_required_fields(
#     driver,
#     username,
#     password,
#     error_field,
#     expected_message
# ):
#     """TC003、TC004：登录必填项校验"""
#
#     # 1. 打开登录页面
#     page = LoginPage(driver).open()
#
#     # 2. 输入对应测试数据
#     page.login(username, password)
#
#     # 3. 根据测试场景获取对应的错误提示
#     if error_field == "username":
#
#         assert page.get_value(page.USERNAME) == "", (
#             "用户名输入框未成功清空"
#         )
#
#         actual_message = page.get_username_error()
#
#     else:
#
#         assert page.get_value(page.PASSWORD) == "", (
#             "密码输入框未成功清空"
#         )
#
#         actual_message = page.get_password_error()
#
#     # 4. 验证错误提示
#     assert actual_message == expected_message, (
#         f"错误提示不符合预期，实际提示：{actual_message}"
#     )
#
#     # 5. 验证仍停留在登录页面
#     current_path = urlsplit(
#         driver.current_url
#     ).path.rstrip("/")
#
#     assert current_path == "/login", (
#         f"当前页面路径异常：{current_path}"
#     )
#
#     # 6. 验证没有生成登录 Token
#     assert driver.get_cookie("Admin-Token") is None, (
#         "必填项校验失败时不应生成登录 Token"
#     )

@allure.epic("若依后台管理系统")
@allure.feature("登录模块")
@allure.story("异常登录")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize(
    "case",
    LOGIN_CASES,
    ids=lambda case: case["case_id"]
)
def test_login_invalid_cases(driver, case):
    """TC002、TC003、TC004：异常登录测试"""

    # 动态设置测试用例标题
    allure.dynamic.title(case["title"])

    logger.info(
        "%s：开始执行异常登录测试",
        case["case_id"]
    )

    with allure.step("读取并解析 YAML 测试数据"):
        # 1. 解析 YAML 中的账号密码占位符
        credentials = {
            "${USERNAME}": USERNAME,
            "${PASSWORD}": PASSWORD
        }

        username = credentials.get(
            case["username"],
            case["username"]
        )

        password = credentials.get(
            case["password"],
            case["password"]
        )



    with allure.step("打开登录页面"):
        # 2. 打开登录页面
        page = LoginPage(driver).open()
    logger.info(
        "%s：登录页面打开成功",
        case["case_id"]
    )

    with allure.step("输入测试数据并提交登录表单"):
        # 3. 根据 YAML 数据输入账号密码
        page.login(username, password)
        logger.info(
            "%s：已提交登录表单",
            case["case_id"]
        )

    with allure.step("获取并验证错误提示"):
        # 4. 根据不同测试场景获取错误提示
        if case["check_type"] == "toast":

            actual_message = page.get_error_message()

            assert case["expected_message"] in actual_message, (
                f"登录失败提示不符合预期：{actual_message}"
            )

        elif case["check_type"] == "username":

            assert page.get_value(page.USERNAME) == "", (
                "用户名输入框未成功清空"
            )

            actual_message = page.get_username_error()

            assert actual_message == case["expected_message"], (
                f"用户名校验提示异常：{actual_message}"
            )

        elif case["check_type"] == "password":

            assert page.get_value(page.PASSWORD) == "", (
                "密码输入框未成功清空"
            )

            actual_message = page.get_password_error()

            assert actual_message == case["expected_message"], (
                f"密码校验提示异常：{actual_message}"
            )

        else:
            pytest.fail(
                f"未知的错误提示类型：{case['check_type']}"
            )

        logger.info(
            "%s：错误提示校验通过",
            case["case_id"]
        )


    with allure.step("验证仍然停留在登录页面"):
        # 5. 验证仍停留在登录页面
        current_path = urlsplit(
            driver.current_url
        ).path.rstrip("/")

        assert current_path == "/login", (
            f"当前页面路径异常：{current_path}"
        )

    with allure.step("验证未生成登录 Token"):
        # 6. 验证没有生成登录 Token
        assert driver.get_cookie("Admin-Token") is None, (
            "异常登录不应生成 Admin-Token"
        )

    logger.info(
        "%s：测试执行通过",
        case["case_id"]
    )


@allure.epic("若依后台管理系统")
@allure.feature("登录模块")
@allure.story("退出登录")
@allure.title("TC005：验证用户正常退出登录")
@allure.severity(allure.severity_level.CRITICAL)
def test_logout_success(driver):
    """TC005：验证用户正常退出登录"""

    logger.info("TC005：开始执行退出登录测试")
    with allure.step("使用正确账号密码登录系统"):
        # 1. 打开登录页面并成功登录
        login_page = LoginPage(driver).open()
        login_page.login(USERNAME, PASSWORD)
        login_page.wait_for_login_success()

        # 确认退出前已经获得登录 Token
        assert driver.get_cookie("Admin-Token") is not None, (
            "登录失败，未获得登录 Token"
        )

    # 2. 创建后台首页对象
    home_page = HomePage(driver)

    with allure.step("打开用户菜单并点击退出登录"):
        # 3. 鼠标悬停头像，点击退出登录
        home_page.open_user_menu()
        logger.info("TC005：用户下拉菜单已打开")

        home_page.click_logout()
        logger.info("TC005：已点击退出登录")

    with allure.step("验证退出登录确认弹窗"):
        # 4. 验证退出确认弹窗
        confirm_message = home_page.get_confirm_message()

        assert "确定注销并退出系统吗？" in confirm_message, (
            f"退出确认提示异常：{confirm_message}"
        )


    with allure.step("确认退出并等待返回登录页面"):
        # 5. 点击确定并等待退出成功
        home_page.confirm_logout()
        home_page.wait_for_logout_success()
        logger.info("TC005：已确认退出")

    with allure.step("验证登录路由和 Token 清除"):
        # 6. 验证返回登录页面
        current_path = urlsplit(
            driver.current_url
        ).path.rstrip("/")

        assert current_path == "/login", (
            f"退出后未返回登录页面：{current_path}"
        )

        # 7. 验证登录 Token 已清除
        assert driver.get_cookie("Admin-Token") is None, (
            "退出后登录 Token 未清除"
        )

    with allure.step("退出后尝试直接访问后台首页"):

        # 8. 尝试直接访问后台首页
        driver.get(f"{BASE_URL}/index")

        # 9. 等待系统重新跳转到登录页
        login_page.wait.until(
            lambda d: urlsplit(
                d.current_url
            ).path.rstrip("/") == "/login"
        )
        logger.info("TC005：已成功返回登录页面")

        # 10. 验证登录页面实际显示
        login_page.wait_visible(login_page.USERNAME)

        logger.info("TC005：未登录访问后台权限校验通过")

        assert driver.get_cookie("Admin-Token") is None, (
            "退出后访问后台不应重新获得登录 Token"
        )
