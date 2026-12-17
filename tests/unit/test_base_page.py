
import pytest

from unittest.mock import Mock

from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    TimeoutException,
    InvalidSelectorException,
    StaleElementReferenceException,
    ElementClickInterceptedException
)

from pages.base_page import BasePage


LOCATOR = (By.ID, "demo")

pytestmark = pytest.mark.unit
@pytest.fixture
def page():
    """创建不依赖真实浏览器的页面对象"""

    return BasePage(Mock(), timeout=1)


def test_wait_timeout_message(page):
    """验证等待超时诊断信息"""

    with pytest.raises(TimeoutException) as exc:

        page.wait_until(
            lambda driver: False,
            description="等待测试元素",
            locator=LOCATOR
        )

    message = str(exc.value)

    assert "BasePage" in message
    assert "等待测试元素" in message
    assert "demo" in message

    assert isinstance(
        exc.value.__cause__,
        TimeoutException
    )


def test_find_elements_empty(page):
    """验证无匹配元素时返回空列表"""

    page.driver.find_elements.return_value = []

    assert page.find_elements(LOCATOR) == []


def test_is_visible_success(page):
    """验证元素可见时返回True"""

    page.wait_visible = Mock(return_value=Mock())

    assert page.is_visible(LOCATOR) is True


def test_is_visible_timeout(page):
    """验证等待超时时返回False"""

    page.wait_visible = Mock(
        side_effect=TimeoutException()
    )

    assert page.is_visible(LOCATOR) is False


def test_is_visible_invalid_selector(page):
    """验证定位器异常不会被隐藏"""

    page.wait_visible = Mock(
        side_effect=InvalidSelectorException()
    )

    with pytest.raises(InvalidSelectorException):

        page.is_visible(LOCATOR)


@pytest.mark.parametrize(
    "error_type",
    [
        StaleElementReferenceException,
        ElementClickInterceptedException
    ]
)
def test_click_retry(page, error_type):
    """验证可恢复点击异常能够重新定位并重试"""

    element = Mock()

    element.is_displayed.return_value = True
    element.is_enabled.return_value = True

    # 第一次点击失败，第二次点击成功
    element.click.side_effect = [
        error_type(),
        None
    ]

    page.driver.find_element.return_value = element

    result = page.click(LOCATOR)

    assert result is element
    assert element.click.call_count == 2
    assert page.driver.find_element.call_count == 2


def test_input_text(page):
    """验证输入框清空、输入及返回值"""

    element = Mock()

    page.wait_visible = Mock(
        return_value=element
    )

    result = page.input_text(
        LOCATOR,
        "hello"
    )

    element.clear.assert_called_once()

    element.send_keys.assert_called_once_with(
        "hello"
    )

    assert result is element
