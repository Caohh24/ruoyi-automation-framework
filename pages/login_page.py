"""若依 Vue2 登录页的页面对象。"""
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from urllib.parse import urlsplit

from config.settings import BASE_URL
from pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME = (By.CSS_SELECTOR, '.login-form input[placeholder="账号"]')
    PASSWORD = (By.CSS_SELECTOR, '.login-form input[placeholder="密码"]')
    LOGIN_BUTTON = (By.CSS_SELECTOR, '.login-form button.el-button--primary')
    CAPTCHA_IMAGE = (By.CSS_SELECTOR, '.login-form .login-code-img')
    ERROR_LOCATOR = (By.CSS_SELECTOR, ".el-message--error .el-message__content")
    NAVBAR = (By.CSS_SELECTOR, '.navbar')
    USERNAME_ERROR = (By.XPATH, '//input[@placeholder="账号"]/ancestor::div[contains(@class,"el-form-item")][1]//div[contains(@class,"el-form-item__error")]')
    PASSWORD_ERROR = (By.XPATH, '//input[@placeholder="密码"]/ancestor::div[contains(@class,"el-form-item")][1]//div[contains(@class,"el-form-item__error")]')

    def __init__(self, driver):
        super().__init__(driver)

    def open(self):
        self.driver.get(f"{BASE_URL}/login")
        self.wait.until(EC.visibility_of_element_located(self.USERNAME))
        return self

    def login(self, username, password):
        username_input = self.wait_visible(self.USERNAME)
        username_input.send_keys(Keys.CONTROL, "a")
        username_input.send_keys(Keys.BACKSPACE)

        if username:
            username_input.send_keys(username)

        password_input = self.wait_visible(self.PASSWORD)
        password_input.send_keys(Keys.CONTROL, "a")
        password_input.send_keys(Keys.BACKSPACE)

        if password:
            password_input.send_keys(password)

        # 本练习的前提：在你自己的本地若依环境关闭登录验证码。
        if any(el.is_displayed() for el in self.driver.find_elements(*self.CAPTCHA_IMAGE)):
            raise AssertionError(
                "发现登录验证码。请在自己的本地测试环境的系统管理 > 参数设置中，"
                "将 sys.account.captchaEnabled 改成 false，然后刷新页面。"
            )

        self.wait.until(EC.element_to_be_clickable(self.LOGIN_BUTTON)).click()

    def wait_for_login_success(self):
        """等待若依后台登录成功"""

        # 等待跳转到后台首页
        self.wait.until(lambda d: urlsplit(d.current_url).path.rstrip("/") == "/index")
        # 确认后台导航栏显示
        self.wait.until(EC.visibility_of_element_located(self.NAVBAR))

        print("[登录成功] 当前URL:", self.driver.current_url, flush=True)



    def get_text(self, locator):
        """等待指定元素可见，并获取文本"""
        element = self.wait_visible(locator)
        return element.text.strip()


    def get_error_message(self):
        """获取密码错误登录失败的错误提示"""
        # 获取错误提示文本
        return self.get_text(self.ERROR_LOCATOR)

    def get_username_error(self):
        """获取用户名必填提示"""
        return self.get_text(self.USERNAME_ERROR)

    def get_password_error(self):
        """获取密码必填提示"""
        return self.get_text(self.PASSWORD_ERROR)