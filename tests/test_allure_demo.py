
import allure

from pages.login_page import LoginPage


@allure.feature("框架功能验证")
@allure.title("临时验证 Allure 失败截图")
def test_allure_demo(driver):

    with allure.step("打开若依登录页面"):
        LoginPage(driver).open()

    with allure.step("故意制造断言失败"):
        assert False, "验证 Allure 失败截图功能"
