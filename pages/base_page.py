
# BasePage 负责提供通用的 Selenium 操作，
# 具体页面类负责处理各自的业务。

from typing import Any, Callable, TypeVar

from selenium.common.exceptions import (
    TimeoutException,
    StaleElementReferenceException,
    ElementClickInterceptedException
)

from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


Locator = tuple[str, str]
T = TypeVar("T")


class BasePage:
    """所有页面类的基础父类"""

    def __init__(
            self,
            driver: WebDriver,
            timeout: float = 20
    ) -> None:

        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    # ==========================
    # 一、统一等待机制
    # ==========================

    def wait_until(
            self,
            condition: Callable[[WebDriver], T],
            *,
            description: str,
            locator: Locator | None = None
    ) -> T:
        """统一执行显式等待并提供超时诊断信息"""

        try:
            return self.wait.until(condition)

        except TimeoutException as exc:

            message = (
                f"\n页面对象：{self.__class__.__name__}"
                f"\n等待条件：{description}"
                f"\n等待时间：{self.timeout} 秒"
            )

            if locator is not None:
                message += (
                    f"\n定位方式：{locator[0]}"
                    f"\n定位表达式：{locator[1]}"
                )

            if exc.msg:
                message += (
                    f"\n原始异常信息：{exc.msg}"
                )

            raise TimeoutException(
                message,
                screen=exc.screen,
                stacktrace=exc.stacktrace
            ) from exc

    # ==========================
    # 二、元素查找
    # ==========================

    def find_element(
            self,
            locator: Locator
    ) -> WebElement:
        """查找第一个匹配元素，不主动执行显式等待"""

        return self.driver.find_element(*locator)

    def find_elements(
            self,
            locator: Locator
    ) -> list[WebElement]:
        """查找所有匹配元素，无匹配时返回空列表"""

        return self.driver.find_elements(*locator)

    # ==========================
    # 三、元素等待
    # ==========================

    def wait_visible(
            self,
            locator: Locator
    ) -> WebElement:
        """等待元素可见"""

        return self.wait_until(
            EC.visibility_of_element_located(locator),
            description="等待元素可见",
            locator=locator
        )

    def wait_invisible(
            self,
            locator: Locator
    ) -> bool | WebElement:
        """等待元素不可见或不存在"""

        return self.wait_until(
            EC.invisibility_of_element_located(locator),
            description="等待元素不可见",
            locator=locator
        )

    def wait_clickable(
            self,
            locator: Locator
    ) -> WebElement:
        """等待元素可见且处于启用状态"""

        return self.wait_until(
            EC.element_to_be_clickable(locator),
            description="等待元素可以点击",
            locator=locator
        )

    # ==========================
    # 四、元素操作
    # ==========================

    def click(
            self,
            locator: Locator
    ) -> WebElement:
        """点击元素，处理可恢复的元素失效及遮挡异常"""

        def click_element(driver):

            try:
                element = EC.element_to_be_clickable(
                    locator
                )(driver)

                if not element:
                    return False

                element.click()

                return element

            except (
                    StaleElementReferenceException,
                    ElementClickInterceptedException
            ):
                return False

        return self.wait_until(
            click_element,
            description="等待元素点击成功",
            locator=locator
        )

    def input_text(
            self,
            locator: Locator,
            text: str | None
    ) -> WebElement:
        """清空输入框并输入内容"""

        element = self.wait_visible(locator)

        element.clear()

        if text:
            element.send_keys(text)

        return element

    # ==========================
    # 五、元素信息获取
    # ==========================

    def get_text(
            self,
            locator: Locator
    ) -> str:
        """获取元素文本"""

        element = self.wait_visible(locator)

        return element.text.strip()

    def get_value(
            self,
            locator: Locator
    ) -> Any:
        """获取元素当前的 value 属性值"""

        element = self.wait_visible(locator)

        return element.get_property("value")

    # ==========================
    # 六、元素状态判断
    # ==========================

    def is_visible(
            self,
            locator: Locator
    ) -> bool:
        """判断元素能否在指定时间内达到可见状态"""

        try:
            self.wait_visible(locator)

            return True

        except TimeoutException:
            return False
