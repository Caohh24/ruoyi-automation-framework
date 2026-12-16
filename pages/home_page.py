from urllib.parse import urlsplit

from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class HomePage(BasePage):

    # 用户头像区域
    AVATAR = (
        By.CSS_SELECTOR,
        ".navbar .avatar-wrapper"
    )

    # 退出登录菜单
    LOGOUT_BUTTON = (
        By.XPATH,
        '//li[contains(@class,"el-dropdown-menu__item")'
        ' and normalize-space(.)="退出登录"]'
    )

    # 退出确认弹窗
    CONFIRM_BOX = (
        By.CSS_SELECTOR,
        ".el-message-box"
    )

    # 弹窗中的确定按钮
    CONFIRM_BUTTON = (
        By.XPATH,
        '//div[contains(@class,"el-message-box__btns")]'
        '//button[normalize-space(.)="确定"]'
    )

    def __init__(self, driver):
        super().__init__(driver)

    def open_user_menu(self):
        """鼠标悬停用户头像，打开下拉菜单"""

        avatar = self.wait.until(
            EC.visibility_of_element_located(self.AVATAR)
        )

        ActionChains(self.driver).move_to_element(
            avatar
        ).perform()

    def click_logout(self):
        """点击退出登录"""

        self.wait.until(
            EC.element_to_be_clickable(self.LOGOUT_BUTTON)
        ).click()

    def get_confirm_message(self):
        """获取退出确认弹窗内容"""

        element = self.wait.until(
            EC.visibility_of_element_located(self.CONFIRM_BOX)
        )

        return element.text.strip()

    def confirm_logout(self):
        """点击确定，完成退出登录"""

        self.wait.until(
            EC.element_to_be_clickable(self.CONFIRM_BUTTON)
        ).click()

    def wait_for_logout_success(self):
        """等待退出成功并返回登录页"""

        self.wait.until(
            lambda d: urlsplit(
                d.current_url
            ).path.rstrip("/") == "/login"
        )

        self.wait.until(
            lambda d: d.get_cookie("Admin-Token") is None
        )
