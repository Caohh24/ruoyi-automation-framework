"""pytest 全局浏览器 fixture。需要本机安装 Google Chrome。"""
import time
import re
import allure
import pytest
import os

from datetime import datetime
from pathlib import Path
from utils.logger import get_logger
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.login_page import LoginPage
from config.settings import USERNAME, PASSWORD
from urllib.parse import urlsplit, urlunsplit


logger = get_logger()


@pytest.fixture
def driver():

    options = webdriver.ChromeOptions()

    # 读取无头模式配置，默认关闭
    headless = os.getenv(
        "HEADLESS", "false"
    ).lower() == "true"

    if headless:
        # 无头模式
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
    else:
        # 正常显示浏览器
        options.add_argument("--start-maximized")

    driver = webdriver.Chrome(options=options)


    try:
        yield driver
    finally:
        time.sleep(1)
        driver.quit()




@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """统一记录测试结果及失败诊断信息"""

    outcome = yield
    report = outcome.get_result()

    # 1. 记录各执行阶段及耗时
    logger.info(
        "用例：%s | 阶段：%s | 结果：%s | 耗时：%.2fs",
        item.nodeid,
        report.when,
        report.outcome,
        report.duration
    )

    # 2. 仅失败时执行后续诊断
    if not report.failed:
        return

    stage = report.when

    def mask_text(value):
        """对已配置的登录密码进行基础脱敏"""

        text = str(value)

        if PASSWORD:
            text = text.replace(PASSWORD, "***")

        return text

    def attach_text(name, value):
        """添加文本附件，避免诊断异常影响原始测试结果"""

        try:
            allure.attach(
                mask_text(value),
                name=name,
                attachment_type=allure.attachment_type.TEXT
            )

        except Exception:
            logger.exception(
                "Allure文本附件添加失败：%s",
                name
            )

    # 3. 保存失败阶段及异常信息
    error_message = mask_text(report.longreprtext)

    logger.error(
        "测试失败：%s | 阶段：%s\n%s",
        item.nodeid,
        stage,
        error_message
    )

    attach_text(
        f"{stage}阶段失败信息",
        error_message
    )

    # 4. 获取浏览器对象
    driver = getattr(item, "funcargs", {}).get("driver")

    if driver is None:

        logger.info(
            "当前用例没有浏览器对象，跳过截图：%s",
            item.nodeid
        )

        return

    # Teardown报告生成时，浏览器可能已经关闭
    if stage == "teardown":

        logger.info(
            "Teardown阶段已记录异常信息，跳过浏览器截图"
        )

        return

    # 5. 保存失败截图
    try:

        screenshot_dir = (
            Path(__file__).resolve().parent
            / "reports"
            / "screenshots"
        )

        screenshot_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        case_name = re.sub(
            r"[^A-Za-z0-9_.-]+",
            "_",
            item.nodeid
        )[:100]

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        screenshot_path = screenshot_dir / (
            f"{case_name}_{stage}_{timestamp}.png"
        )

        success = driver.save_screenshot(
            str(screenshot_path)
        )

        if success:

            allure.attach.file(
                str(screenshot_path),
                name=f"{stage}阶段失败截图",
                attachment_type=allure.attachment_type.PNG
            )

            logger.info(
                "失败截图已保存：%s",
                screenshot_path
            )

        else:
            logger.warning("浏览器截图保存失败")

    except Exception:

        logger.exception(
            "失败截图处理异常：%s",
            item.nodeid
        )

    # 6. 添加页面URL，去除查询参数及片段
    try:

        parts = urlsplit(driver.current_url)

        safe_url = urlunsplit((
            parts.scheme,
            parts.netloc.rsplit("@", 1)[-1],
            parts.path,
            "",
            ""
        ))

        attach_text("失败时页面URL", safe_url)

    except Exception:
        logger.exception("获取失败页面URL异常")

    # 7. 添加页面标题
    try:
        attach_text("失败时页面标题", driver.title)

    except Exception:
        logger.exception("获取失败页面标题异常")



@pytest.fixture(scope="function")
def logged_in_driver(driver):
    """提供已经登录成功的浏览器对象"""

    login_page = LoginPage(driver)

    # 打开登录页面
    login_page.open()

    time.sleep(1)
    # 执行登录
    login_page.login(USERNAME, PASSWORD)

    # 等待登录成功
    login_page.wait_for_login_success()
    # 返回已登录的浏览器对象
    return driver