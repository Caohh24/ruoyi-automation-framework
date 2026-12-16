
from typing import Callable

from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    StaleElementReferenceException,
    ElementClickInterceptedException
)

from pages.base_page import BasePage, Locator


class UIComponents:
    """若依 Element UI 公共组件操作"""

    def __init__(self, page: BasePage):
        self.page = page

    # ==========================
    # 一、Navigation 菜单导航
    # ==========================

    def open_menu(
            self,
            parent_locator: Locator,
            menu_locator: Locator,
            ready_locator: Locator
    ) -> None:
        """进入指定菜单并等待目标页面加载"""

        menus = self.page.find_elements(
            menu_locator
        )

        # 子菜单未显示时，先展开父菜单
        if not any(
            menu.is_displayed()
            for menu in menus
        ):
            self.page.click(parent_locator)

        # 点击目标菜单
        self.page.click(menu_locator)

        # 等待目标页面加载
        self.page.wait_visible(ready_locator)

    # ==========================
    # 二、Toast 消息提示
    # ==========================

    def get_latest_message(
            self,
            locator: Locator
    ) -> str | bool:
        """获取最新可见的非空操作消息"""

        elements = self.page.find_elements(
            locator
        )

        for element in reversed(elements):

            try:
                if element.is_displayed():

                    message = element.text.strip()

                    if message:
                        return message

            except StaleElementReferenceException:
                continue

        return False

    # ==========================
    # 三、Select 单选下拉框
    # ==========================

    def select_single_option(
            self,
            select_locator: Locator,
            option_locator: Locator,
            expected_value: str
    ) -> bool:
        """选择唯一可操作的选项并验证选中值"""

        # 1. 打开下拉框
        self.page.click(select_locator)

        # 2. 查找并点击可操作选项
        def click_option(driver):

            try:

                options = driver.find_elements(
                    *option_locator
                )

                visible_options = [
                    option
                    for option in options
                    if option.is_displayed()
                    and option.is_enabled()
                    and "is-disabled" not in (
                        option.get_attribute("class") or ""
                    ).split()
                ]

                # 避免点击隐藏或重复选项
                if len(visible_options) != 1:
                    return False

                visible_options[0].click()

                return True

            except (
                    StaleElementReferenceException,
                    ElementClickInterceptedException
            ):
                return False

        self.page.wait_until(
            click_option,
            description=f"点击下拉选项：{expected_value}",
            locator=option_locator
        )

        # 3. 验证下拉框实际选中值
        def check_value(driver):

            try:

                element = driver.find_element(
                    *select_locator
                )

                return (
                    element.get_property("value")
                    == expected_value
                )

            except StaleElementReferenceException:
                return False

        return self.page.wait_until(
            check_value,
            description=f"验证下拉框选中值：{expected_value}",
            locator=select_locator
        )

    # ==========================
    # 四、Table 表格等待
    # ==========================

    def wait_for_records(
            self,
            is_loading: Callable[[], bool],
            read_records: Callable[[], list[dict] | None],
            *,
            description: str
    ) -> list[dict]:
        """等待表格加载完成并返回非空有效记录"""

        def check_records(driver):

            try:

                if is_loading():
                    return False

                records = read_records()

                return records or False

            except StaleElementReferenceException:
                return False

        return self.page.wait_until(
            check_records,
            description=description
        )

    # ==========================
    # 五、Form 字段校验
    # ==========================

    @staticmethod
    def get_form_error_locator(
            input_locator: Locator
    ) -> Locator:
        """根据输入框XPath生成表单错误提示定位器"""

        if input_locator[0] != By.XPATH:
            raise ValueError(
                "表单错误定位需要使用XPath定位器"
            )

        return (
            By.XPATH,
            input_locator[1] +
            "/ancestor::div["
            "contains(concat(' ',normalize-space(@class),' '),"
            "' el-form-item ')][1]"
            "//div[contains(@class,'el-form-item__error')]"
        )
