from components.ui_components import UIComponents
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    StaleElementReferenceException,
    ElementClickInterceptedException
)
from pages.base_page import BasePage


class PostPage(BasePage):
    """若依岗位管理页面对象"""

    # ==========================
    # 一、页面元素定位器
    # ==========================

    # 系统管理菜单
    SYSTEM_MENU = (
        By.XPATH,
        "//div[contains(@class,'el-submenu__title')]"
        "[.//span[normalize-space()='系统管理']]"
    )

    # 岗位管理菜单
    POST_MENU = (
        By.XPATH,
        "//li[@role='menuitem' and "
        "contains(@class,'el-menu-item')]"
        "[.//span[normalize-space()='岗位管理']]"
    )

    # 岗位编码查询输入框
    POST_CODE_INPUT = (
        By.CSS_SELECTOR,
        '.app-container > .el-form '
        'input[placeholder="请输入岗位编码"]'
    )

    # 岗位名称查询输入框
    POST_NAME_INPUT = (
        By.CSS_SELECTOR,
        '.app-container > .el-form '
        'input[placeholder="请输入岗位名称"]'
    )

    # 岗位状态查询下拉框
    POST_STATUS_SELECT = (
        By.CSS_SELECTOR,
        '.app-container > .el-form '
        'input[placeholder="岗位状态"]'
    )

    # 搜索按钮
    SEARCH_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'app-container')]"
        "/form[contains(@class,'el-form')]"
        "//button[.//span[normalize-space()='搜索']]"
    )

    # 重置按钮
    RESET_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'app-container')]"
        "/form[contains(@class,'el-form')]"
        "//button[.//span[normalize-space()='重置']]"
    )

    # 岗位列表表格
    POST_TABLE = (
        By.CSS_SELECTOR,
        ".app-container > .el-table"
    )

    # 岗位表格数据行
    TABLE_ROWS = (
        By.CSS_SELECTOR,
        ".app-container > .el-table "
        ".el-table__body-wrapper "
        "tbody tr.el-table__row"
    )

    # 表格无数据提示
    EMPTY_TEXT = (
        By.CSS_SELECTOR,
        ".app-container > .el-table "
        ".el-table__body-wrapper "
        ".el-table__empty-text"
    )

    # 岗位列表加载遮罩
    POST_TABLE_LOADING_MASK = (
        By.CSS_SELECTOR,
        ".app-container > .el-table "
        ".el-loading-mask"
    )

    # ==========================
    # 新增岗位相关定位器
    # ==========================

    # 新增岗位按钮
    ADD_POST_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'app-container')]"
        "//button[.//span[normalize-space()='新增']]"
    )

    # 新增岗位弹窗XPath
    ADD_POST_DIALOG_XPATH = (
        "(//div[contains(concat(' ',"
        "normalize-space(@class),' '),' el-dialog ')]"
        "[.//span[contains(@class,'el-dialog__title') "
        "and normalize-space()='添加岗位']])[last()]"
    )

    # 新增岗位弹窗
    ADD_POST_DIALOG = (
        By.XPATH,
        ADD_POST_DIALOG_XPATH
    )

    # 岗位名称
    ADD_POST_NAME_INPUT = (
        By.XPATH,
        ADD_POST_DIALOG_XPATH +
        "//input[@placeholder='请输入岗位名称']"
    )

    # 岗位编码
    ADD_POST_CODE_INPUT = (
        By.XPATH,
        ADD_POST_DIALOG_XPATH +
        "//input[@placeholder='请输入编码名称']"
    )

    # 岗位顺序
    ADD_POST_SORT_INPUT = (
        By.XPATH,
        ADD_POST_DIALOG_XPATH +
        "//div[contains(@class,'el-form-item')]"
        "[.//label[normalize-space()='岗位顺序']]"
        "//input"
    )

    # 岗位状态单选框组
    ADD_POST_STATUS_GROUP = (
        By.XPATH,
        ADD_POST_DIALOG_XPATH +
        "//div[contains(@class,'el-radio-group')]"
    )

    # 岗位备注
    ADD_POST_REMARK_INPUT = (
        By.XPATH,
        ADD_POST_DIALOG_XPATH +
        "//textarea[@placeholder='请输入内容']"
    )

    # 新增确定按钮
    ADD_POST_SUBMIT_BUTTON = (
        By.XPATH,
        ADD_POST_DIALOG_XPATH +
        "//div[contains(@class,'dialog-footer')]"
        "//button[contains(@class,'el-button--primary')]"
    )

    # 新增取消按钮
    ADD_POST_CANCEL_BUTTON = (
        By.XPATH,
        ADD_POST_DIALOG_XPATH +
        "//div[contains(@class,'dialog-footer')]"
        "//button[not(contains(@class,'el-button--primary'))]"
    )

    # 新增岗位表单字段映射
    ADD_POST_FORM_INPUTS = {
        "post_name": ADD_POST_NAME_INPUT,
        "post_code": ADD_POST_CODE_INPUT,
        "post_sort": ADD_POST_SORT_INPUT,
        "remark": ADD_POST_REMARK_INPUT
    }

    # 操作结果消息
    POST_RESULT_MESSAGE = (
        By.CSS_SELECTOR,
        ".el-message__content"
    )

    # ==========================
    # 删除岗位相关定位器
    # ==========================

    # 删除确认弹窗
    DELETE_POST_CONFIRM_DIALOG = (
        By.XPATH,
        "(//div[contains(concat(' ',"
        "normalize-space(@class),' '),"
        "' el-message-box ')])[last()]"
    )

    # 删除确认提示内容
    DELETE_POST_CONFIRM_MESSAGE = (
        By.XPATH,
        DELETE_POST_CONFIRM_DIALOG[1] +
        "//div[contains(@class,'el-message-box__message')]"
    )

    # 删除确定按钮
    DELETE_POST_CONFIRM_BUTTON = (
        By.XPATH,
        DELETE_POST_CONFIRM_DIALOG[1] +
        "//button[contains(@class,'el-button--primary')]"
        "[.//span[normalize-space()='确定']]"
    )

    # 修改岗位弹窗 XPath
    EDIT_POST_DIALOG_XPATH = (
        "(//div[contains(concat(' ',normalize-space(@class),' '),"
        "' el-dialog ')]"
        "[.//span[contains(@class,'el-dialog__title') "
        "and normalize-space()='修改岗位']])[last()]"
    )

    # 修改岗位弹窗
    EDIT_POST_DIALOG = (
        By.XPATH,
        EDIT_POST_DIALOG_XPATH
    )

    # 顶部工具栏修改按钮
    TOOLBAR_EDIT_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'app-container')]"
        "/div[contains(@class,'el-row') "
        "and contains(@class,'mb8')]"
        "//button[.//span[normalize-space()='修改']]"
    )

    # 顶部工具栏删除按钮
    BATCH_DELETE_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'app-container')]"
        "/div[contains(@class,'el-row') "
        "and contains(@class,'mb8')]"
        "//button[.//span[normalize-space()='删除']]"
    )

    # 数据行中的原生复选框
    ROW_CHECKBOX_INPUT = (
        By.CSS_SELECTOR,
        "td:first-child input.el-checkbox__original"
    )

    # ==========================
    # 二、页面导航方法
    # ==========================

    def open_post_management(self):
        """进入岗位管理页面"""

        UIComponents(self).open_menu(
            parent_locator=self.SYSTEM_MENU,
            menu_locator=self.POST_MENU,
            ready_locator=self.POST_CODE_INPUT
        )

    def is_post_management_page(self):
        """判断是否正常进入岗位管理页面"""

        required_elements = [
            self.POST_CODE_INPUT,
            self.POST_NAME_INPUT,
            self.POST_STATUS_SELECT,
            self.SEARCH_BUTTON,
            self.RESET_BUTTON,
            self.POST_TABLE
        ]

        return all(
            self.is_visible(locator)
            for locator in required_elements
        )


    # ==========================
    # 三、岗位查询业务方法
    # ==========================

    def search_posts(
            self,
            *,
            post_code="",
            post_name="",
            status=None
    ):
        """根据岗位编码、名称及状态查询岗位"""

        # 1. 输入岗位编码
        self.input_text(
            self.POST_CODE_INPUT,
            post_code
        )

        # 2. 输入岗位名称
        self.input_text(
            self.POST_NAME_INPUT,
            post_name
        )

        # 3. 如果传入状态，则选择对应选项
        if status is not None:
            self.select_post_status(status)

        # 4. 点击搜索
        self.click(self.SEARCH_BUTTON)

    def reset_search(self):
        """重置岗位查询条件"""

        self.click(self.RESET_BUTTON)

    def get_search_form_values(self):
        """获取当前查询表单的数据"""

        return {
            "post_code": self.get_value(
                self.POST_CODE_INPUT
            ),

            "post_name": self.get_value(
                self.POST_NAME_INPUT
            ),

            "status": self.get_value(
                self.POST_STATUS_SELECT
            )
        }

    def get_post_status_option_locator(self, status):
        """根据状态文字动态定位下拉选项"""

        if status not in ("正常", "停用"):
            raise ValueError(
                f"不支持的岗位状态：{status}"
            )

        return (
            By.XPATH,
            "//div[contains(concat(' ',normalize-space(@class),' '),"
            "' el-select-dropdown ')]"
            "//li[contains(concat(' ',normalize-space(@class),' '),"
            "' el-select-dropdown__item ')]"
            f"[normalize-space(.)='{status}']"
        )

    def select_post_status(self, status):
        """选择岗位查询状态"""

        option_locator = (
            self.get_post_status_option_locator(status)
        )

        return UIComponents(self).select_single_option(
            select_locator=self.POST_STATUS_SELECT,
            option_locator=option_locator,
            expected_value=status
        )

    # ==========================
    # 四、岗位列表数据获取方法
    # ==========================

    def _is_post_table_loading(self):
        """判断岗位表格是否正在加载"""

        return any(
            element.is_displayed()
            for element in self.find_elements(
                self.POST_TABLE_LOADING_MASK
            )
        )

    def _read_post_records(self):
        """读取当前岗位表格数据"""

        rows = self.find_elements(
            self.TABLE_ROWS
        )

        records = []

        for row in rows:

            cells = row.find_elements(
                By.CSS_SELECTOR,
                "td"
            )

            # 表格可能正在渲染
            if len(cells) < 7:
                return None

            records.append({

                "post_id": cells[1].text.strip(),

                "post_code": cells[2].text.strip(),

                "post_name": cells[3].text.strip(),

                "post_sort": cells[4].text.strip(),

                "status": cells[5].text.strip(),

                "create_time": cells[6].text.strip()

            })

        return records

    def wait_for_post_records(self):
        """等待岗位列表加载并返回非空记录"""

        return UIComponents(self).wait_for_records(
            is_loading=self._is_post_table_loading,
            read_records=self._read_post_records,
            description="等待岗位列表数据加载"
        )

    def wait_for_empty_result(self):
        """等待岗位列表进入无数据状态"""

        def check_empty(driver):

            try:

                if self._is_post_table_loading():
                    return False

                rows = self.find_elements(
                    self.TABLE_ROWS
                )

                empty_elements = self.find_elements(
                    self.EMPTY_TEXT
                )

                return (
                        not rows
                        and any(
                    element.is_displayed()
                    for element in empty_elements
                )
                )

            except StaleElementReferenceException:

                return False

        return self.wait.until(
            check_empty,
            message="岗位列表未进入预期的无数据状态"
        )

    # ==========================
    # 五、岗位新增业务方法
    # ==========================

    def open_add_post_dialog(self):
        """打开新增岗位弹窗"""

        self.click(self.ADD_POST_BUTTON)

        self.wait_visible(self.ADD_POST_DIALOG)

    def wait_for_add_post_dialog_closed(self):
        """等待新增岗位弹窗关闭"""

        return self.wait_invisible(
            self.ADD_POST_DIALOG
        )

    def cancel_add_post(self):
        """取消新增岗位"""

        self.click(self.ADD_POST_CANCEL_BUTTON)

        return self.wait_for_add_post_dialog_closed()

    def get_add_post_status_locator(self, status):
        """根据状态文字动态定位新增岗位单选框"""

        if status not in ("正常", "停用"):
            raise ValueError(
                f"不支持的岗位状态：{status}"
            )

        return (
            By.XPATH,
            self.ADD_POST_STATUS_GROUP[1] +
            "//label[contains(@class,'el-radio')]"
            "[.//span[contains(@class,'el-radio__label') "
            f"and normalize-space()='{status}']]"
        )

    def select_add_post_status(self, status):
        """选择新增岗位状态"""

        return self.select_post_form_status(
            status,
            editing=False
        )

    def fill_add_post_form(
            self,
            *,
            post_name,
            post_code,
            post_sort=0,
            status="正常",
            remark=""
    ):
        """填写新增岗位表单"""

        self.fill_post_form(
            post_name=post_name,
            post_code=post_code,
            post_sort=post_sort,
            status=status,
            remark=remark,
            editing=False
        )

    def fill_post_form(
            self,
            *,
            post_name,
            post_code,
            post_sort=0,
            status="正常",
            remark="",
            editing=False
    ):
        """填写新增或修改岗位表单"""

        values = {
            "post_name": post_name,
            "post_code": post_code,
            "post_sort": str(post_sort),
            "remark": remark
        }

        # 统一填写普通输入框和数字输入框
        for field, value in values.items():
            add_locator = self.ADD_POST_FORM_INPUTS[field]

            locator = self.get_post_form_locator(
                add_locator,
                editing=editing
            )

            self.input_text(
                locator,
                value
            )

        # 单选框需要单独处理
        self.select_post_form_status(
            status,
            editing=editing
        )

    def fill_edit_post_form(self, post_data):
        """填写修改岗位表单"""

        self.fill_post_form(
            **post_data,
            editing=True
        )

    def get_latest_post_message(self):
        """获取最新的可见操作结果消息"""

        return UIComponents(self).get_latest_message(
            self.POST_RESULT_MESSAGE
        )

    def click_add_post_submit(self):
        """仅点击新增岗位确定按钮"""

        self.click(self.ADD_POST_SUBMIT_BUTTON)

    def submit_add_post(self):
        """提交新增岗位并返回操作结果"""

        # 等待之前的操作消息消失
        self.wait.until(
            lambda driver: not self.get_latest_post_message()
        )

        # 点击确定
        self.click_add_post_submit()

        # 等待本次提交结果
        return self.wait.until(
            lambda driver: self.get_latest_post_message(),
            message="未获取到新增岗位结果消息"
        )

    def add_post(self, post_data):
        """完整新增岗位业务流程"""

        self.open_add_post_dialog()

        self.fill_add_post_form(**post_data)

        return self.submit_add_post()

    def clear_add_post_field(self, field):
        """清空新增岗位表单中的指定字段"""

        locator = self.ADD_POST_FORM_INPUTS[field]

        element = self.wait_visible(locator)

        # 全选输入框内容
        element.send_keys(Keys.CONTROL, "a")

        # 删除内容
        element.send_keys(Keys.BACKSPACE)

        # 触发失焦及组件值更新
        element.send_keys(Keys.TAB)

        return self.wait.until(
            lambda driver: self.get_value(locator) == "",
            message=f"岗位表单字段未成功清空：{field}"
        )

    def get_post_form_error_locator(self, field):
        """根据表单字段动态定位对应错误提示"""

        input_locator = self.ADD_POST_FORM_INPUTS[field]

        return UIComponents.get_form_error_locator(
            input_locator
        )

    def get_post_form_error(self, field):
        """获取指定字段的校验错误提示"""

        locator = self.get_post_form_error_locator(
            field
        )

        return self.get_text(locator)

    def get_post_form_locator(
            self,
            add_locator,
            *,
            editing=False
    ):
        """根据当前业务场景获取岗位表单定位器"""

        if not editing:
            return add_locator

        by, xpath = add_locator

        # 确保传入的是新增弹窗内部的 XPath
        if (
                by != By.XPATH
                or not xpath.startswith(
            self.ADD_POST_DIALOG_XPATH
        )
        ):
            raise ValueError(
                f"不支持转换的表单定位器：{add_locator}"
            )

        # 提取弹窗内部的字段定位表达式
        relative_xpath = xpath[
            len(self.ADD_POST_DIALOG_XPATH):
        ]

        # 将定位范围切换为修改岗位弹窗
        return (
            By.XPATH,
            self.EDIT_POST_DIALOG_XPATH +
            relative_xpath
        )

    def select_post_form_status(
            self,
            status,
            *,
            editing=False
    ):
        """选择新增或修改岗位表单中的状态"""

        add_locator = self.get_add_post_status_locator(
            status
        )

        locator = self.get_post_form_locator(
            add_locator,
            editing=editing
        )

        self.click(locator)

        def check_selected(driver):

            try:

                element = driver.find_element(*locator)

                classes = (
                        element.get_attribute("class") or ""
                ).split()

                return (
                        element.is_displayed()
                        and "is-checked" in classes
                )

            except StaleElementReferenceException:

                return False

        return self.wait.until(
            check_selected,
            message=f"岗位表单状态未正确选中：{status}"
        )

    # ==========================
    # 六、测试岗位精准查询
    # ==========================

    def find_post_by_code(self, post_code):
        """根据完整岗位编码精确查找岗位"""

        return self._find_post_by_field(
            "post_code",
            post_code
        )

    def find_post_by_name(self, post_name):
        """根据完整岗位名称精确查找岗位"""

        return self._find_post_by_field(
            "post_name",
            post_name
        )

    def _find_post_by_field(self, field, expected_value):
        """刷新页面并根据指定字段精确查询岗位"""

        if field not in ("post_code", "post_name"):
            raise ValueError(f"不支持的查询字段：{field}")

        # 使用名称或编码末尾的字母数字部分查询，
        # 避免下划线产生 SQL LIKE 通配符影响
        keyword = expected_value.split("_")[-1]

        if not keyword or not keyword.isalnum():
            raise ValueError(
                f"无效的查询关键词：{keyword}"
            )

        # 1. 刷新页面，建立查询基准
        self.driver.refresh()

        self.wait_visible(self.POST_CODE_INPUT)

        baseline_records = self.wait_for_post_records()

        if not any(
                keyword.casefold()
                not in record[field].casefold()
                for record in baseline_records
        ):
            raise RuntimeError(
                "无法建立可靠的岗位查询基准"
            )

        # 2. 根据指定字段查询
        self.search_posts(**{field: keyword})

        # 3. 等待本次查询结果
        def check_result(driver):

            try:

                if self._is_post_table_loading():
                    return False

                records = self._read_post_records()

                if records is None:
                    return False

                if records:

                    if not all(
                            keyword.casefold()
                            in record[field].casefold()
                            for record in records
                    ):
                        return False

                    return {"records": records}

                empty_elements = self.find_elements(
                    self.EMPTY_TEXT
                )

                if any(
                        element.is_displayed()
                        for element in empty_elements
                ):
                    return {"records": []}

                return False

            except StaleElementReferenceException:
                return False

        result = self.wait.until(
            check_result,
            message=f"岗位查询未完成：{expected_value}"
        )

        # 4. 精确匹配目标记录
        matched_records = [
            record
            for record in result["records"]
            if record[field] == expected_value
        ]

        if len(matched_records) > 1:
            raise AssertionError(
                f"发现重复岗位记录：{expected_value}"
            )

        return (
            matched_records[0]
            if matched_records
            else None
        )

    # ==========================
    # 七、岗位删除业务方法
    # ==========================

    def get_post_row_locator(self, post_id):
        """根据岗位编号动态定位数据行"""

        post_id = str(post_id)

        if not post_id.isdigit():
            raise ValueError(
                f"非法岗位编号：{post_id}"
            )

        return (
            By.XPATH,
            "//div[contains(@class,'app-container')]"
            "//div[contains(@class,'el-table__body-wrapper')]"
            "//tr[contains(@class,'el-table__row')]"
            f"[.//td[2][normalize-space(.)='{post_id}']]"
        )

    def get_delete_post_button_locator(self, post_id):
        """定位指定岗位的数据行删除按钮"""

        row_locator = self.get_post_row_locator(
            post_id
        )

        return (
            By.XPATH,
            row_locator[1] +
            "//button[contains(@class,'el-button--text')]"
            "[.//i[contains(@class,'el-icon-delete')]]"
            "[.//span[normalize-space()='删除']]"
        )

    def delete_post_by_id(self, post_id):
        """
        删除当前列表中指定ID的岗位，并返回操作结果消息。

        调用前必须确认该岗位属于本次测试数据。
        """

        post_id = str(post_id)

        # 1. 检查岗位编号是否合法
        if not post_id.isdigit() or int(post_id) <= 0:
            raise ValueError(
                f"非法岗位编号：{post_id}"
            )

        # 2. 等待之前的操作消息消失
        self.wait.until(
            lambda driver: not self.get_latest_post_message()
        )

        # 3. 点击目标数据行的删除按钮
        self.click(
            self.get_delete_post_button_locator(
                post_id
            )
        )

        # 4. 等待删除确认弹窗
        self.wait_visible(
            self.DELETE_POST_CONFIRM_DIALOG
        )

        # 5. 核对删除提示中的岗位编号
        confirm_message = self.get_text(
            self.DELETE_POST_CONFIRM_MESSAGE
        )

        assert (
                f'岗位编号为"{post_id}"'
                in confirm_message
        ), (
            f"删除确认提示中的岗位编号不匹配："
            f"{confirm_message}"
        )

        # 6. 点击确定按钮
        self.click(
            self.DELETE_POST_CONFIRM_BUTTON
        )

        # 7. 等待删除确认弹窗关闭
        self.wait_invisible(
            self.DELETE_POST_CONFIRM_DIALOG
        )

        # 8. 等待并返回删除操作结果
        return self.wait.until(
            lambda driver: self.get_latest_post_message(),
            message=f"未获取到岗位删除结果：{post_id}"
        )

    def delete_test_post(self, post_code, post_name):
        """安全删除本次测试创建的岗位"""

        # 1. 安全检查
        if not (
                post_code.startswith("autopost")
                and post_name.startswith("auto_post_")
        ):
            raise ValueError(
                "禁止自动删除非测试岗位"
            )

        # 2. 精确查询目标岗位
        record = self.find_post_by_code(
            post_code
        )

        # 3. 如果岗位不存在，则无需删除
        if record is None:
            return False

        # 4. 再次核对岗位名称和编码
        if (
                record["post_name"] != post_name
                or record["post_code"] != post_code
        ):
            raise AssertionError(
                f"岗位身份核对失败，停止删除：{record}"
            )

        post_id = record["post_id"]

        # 5. 复用公共删除方法
        message = self.delete_post_by_id(
            post_id
        )

        # 6. 验证删除成功消息
        assert message == "删除成功", (
            f"测试岗位删除失败：{message}"
        )

        # 7. 刷新并重新查询，确认岗位已被删除
        assert self.find_post_by_code(
            post_code
        ) is None, (
            f"删除后仍然存在测试岗位：{post_code}"
        )

        return True

    # ==========================
    # 八、岗位修改业务方法
    # ==========================

    def get_edit_post_button_locator(self, post_id):
        """根据岗位编号定位对应行的修改按钮"""

        row_locator = self.get_post_row_locator(
            post_id
        )

        return (
            By.XPATH,
            row_locator[1] +
            "//button[contains(@class,'el-button--text')]"
            "[.//i[contains(@class,'el-icon-edit')]]"
            "[.//span[normalize-space()='修改']]"
        )

    def open_edit_post_dialog(self, post_id):
        """打开指定岗位的修改弹窗"""

        self.click(
            self.get_edit_post_button_locator(post_id)
        )

        self.wait_visible(
            self.EDIT_POST_DIALOG
        )

    def get_post_form_values(
            self,
            *,
            editing=False
    ):
        """获取岗位表单的全部字段值"""

        dialog_locator = (
            self.EDIT_POST_DIALOG
            if editing
            else self.ADD_POST_DIALOG
        )

        self.wait_visible(dialog_locator)

        def read_form(driver):

            try:

                values = {}

                # 1. 获取普通输入框中的当前值
                for field, add_locator in (
                        self.ADD_POST_FORM_INPUTS.items()
                ):

                    locator = self.get_post_form_locator(
                        add_locator,
                        editing=editing
                    )

                    element = driver.find_element(
                        *locator
                    )

                    if not element.is_displayed():
                        return False

                    values[field] = element.get_property(
                        "value"
                    )

                # 2. 获取已选中的岗位状态
                selected_statuses = []

                for status in ("正常", "停用"):

                    add_locator = (
                        self.get_add_post_status_locator(
                            status
                        )
                    )

                    locator = self.get_post_form_locator(
                        add_locator,
                        editing=editing
                    )

                    element = driver.find_element(
                        *locator
                    )

                    classes = (
                            element.get_attribute("class")
                            or ""
                    ).split()

                    if (
                            element.is_displayed()
                            and "is-checked" in classes
                    ):
                        selected_statuses.append(status)

                # 3. 单选框应该只有一个选中状态
                if len(selected_statuses) != 1:
                    return False

                values["status"] = selected_statuses[0]

                return values

            except StaleElementReferenceException:

                return False

        return self.wait.until(
            read_form,
            message="未能完整读取岗位表单数据"
        )

    def submit_edit_post(self):
        """提交修改岗位表单并获取操作结果"""

        self.wait.until(
            lambda driver: not self.get_latest_post_message()
        )

        locator = self.get_post_form_locator(
            self.ADD_POST_SUBMIT_BUTTON,
            editing=True
        )

        self.click(locator)

        return self.wait.until(
            lambda driver: self.get_latest_post_message(),
            message="未获取到岗位修改操作结果"
        )

    def wait_for_edit_post_dialog_closed(self):
        """等待修改岗位弹窗关闭"""

        return self.wait_invisible(
            self.EDIT_POST_DIALOG
        )

    def cancel_edit_post(self):
        """取消岗位修改并关闭弹窗"""

        locator = self.get_post_form_locator(
            self.ADD_POST_CANCEL_BUTTON,
            editing=True
        )

        self.click(locator)

        return self.wait_for_edit_post_dialog_closed()

    # ==========================
    # 九、岗位批量操作业务方法
    # ==========================

    def get_post_checkbox_locator(self, post_id):
        """根据岗位ID定位对应行的复选框"""

        row_locator = self.get_post_row_locator(
            post_id
        )

        return (
            By.XPATH,
            row_locator[1] +
            "/td[1]"
            "//label[contains("
            "concat(' ',normalize-space(@class),' '),"
            "' el-checkbox ')]"
        )

    def set_post_selected(
            self,
            post_id,
            selected=True
    ):
        """设置指定岗位复选框的选中状态"""

        locator = self.get_post_checkbox_locator(
            post_id
        )

        # 1. 读取当前选中状态
        def read_checkbox(driver):

            try:

                checkbox = driver.find_element(
                    *locator
                )

                if not checkbox.is_displayed():
                    return False

                native_input = checkbox.find_element(
                    By.CSS_SELECTOR,
                    "input.el-checkbox__original"
                )

                return {
                    "selected": native_input.is_selected()
                }

            except StaleElementReferenceException:
                return False

        current_state = self.wait.until(
            read_checkbox,
            message=f"无法读取岗位复选框：{post_id}"
        )

        # 2. 仅当当前状态与预期不同时点击
        if current_state["selected"] != selected:
            self.click(locator)

        # 3. 等待复选框达到预期状态
        def check_selected(driver):

            state = read_checkbox(driver)

            return (
                    bool(state)
                    and state["selected"] == selected
            )

        return self.wait.until(
            check_selected,
            message=(
                f"岗位 {post_id} 复选框状态异常，"
                f"预期：{selected}"
            )
        )

    def get_selected_post_ids(self):
        """获取当前列表中已选中的岗位ID集合"""

        selected_ids = set()

        rows = self.find_elements(
            self.TABLE_ROWS
        )

        for row in rows:

            checkbox_input = row.find_element(
                *self.ROW_CHECKBOX_INPUT
            )

            if checkbox_input.is_selected():
                cells = row.find_elements(
                    By.CSS_SELECTOR,
                    "td"
                )

                post_id = cells[1].text.strip()

                selected_ids.add(post_id)

        return selected_ids

    def wait_for_batch_selection(
            self,
            expected_ids
    ):
        """等待选中岗位及顶部按钮状态符合预期"""

        expected_ids = {
            str(post_id)
            for post_id in expected_ids
        }

        expected_edit_enabled = (
                len(expected_ids) == 1
        )

        expected_delete_enabled = (
                len(expected_ids) > 0
        )

        def check_selection(driver):

            try:

                if self._is_post_table_loading():
                    return False

                if not self.find_elements(
                        self.TABLE_ROWS
                ):
                    return False

                actual_ids = (
                    self.get_selected_post_ids()
                )

                edit_button = driver.find_element(
                    *self.TOOLBAR_EDIT_BUTTON
                )

                delete_button = driver.find_element(
                    *self.BATCH_DELETE_BUTTON
                )

                return (
                        actual_ids == expected_ids

                        and edit_button.is_enabled()
                        == expected_edit_enabled

                        and delete_button.is_enabled()
                        == expected_delete_enabled
                )

            except StaleElementReferenceException:
                return False

        return self.wait.until(
            check_selection,
            message=(
                f"岗位选中集合或顶部按钮状态异常，"
                f"预期选中ID：{expected_ids}"
            )
        )

    def delete_selected_posts(self, expected_ids):
        """批量删除当前选中的岗位并返回操作消息"""

        expected_ids = {
            str(post_id)
            for post_id in expected_ids
        }

        # 1. 安全检查
        if len(expected_ids) < 2:
            raise ValueError(
                "批量删除至少需要两个不同的岗位ID"
            )

        if not all(
                post_id.isdigit() and int(post_id) > 0
                for post_id in expected_ids
        ):
            raise ValueError(
                f"存在非法岗位ID：{expected_ids}"
            )

        # 2. 等待旧消息消失
        self.wait.until(
            lambda driver: not self.get_latest_post_message()
        )

        # 3. 核对选中状态及按钮状态
        self.wait_for_batch_selection(
            expected_ids
        )

        # 4. 点击顶部删除按钮
        self.click(self.BATCH_DELETE_BUTTON)

        # 5. 等待确认弹窗出现
        self.wait_visible(
            self.DELETE_POST_CONFIRM_DIALOG
        )

        confirm_message = self.get_text(
            self.DELETE_POST_CONFIRM_MESSAGE
        )

        # 6. 提取确认提示中的岗位ID
        prefix = '是否确认删除岗位编号为"'
        suffix = '"的数据项？'

        assert (
                confirm_message.startswith(prefix)
                and confirm_message.endswith(suffix)
        ), (
            f"批量删除确认提示格式异常："
            f"{confirm_message}"
        )

        ids_text = confirm_message[
            len(prefix):-len(suffix)
        ]

        confirm_ids = [
            post_id.strip()
            for post_id in ids_text.split(",")
        ]

        # 7. 核对待删除ID集合及数量
        assert (
                set(confirm_ids) == expected_ids
                and len(confirm_ids) == len(expected_ids)
        ), (
            f"批量删除范围不正确，停止删除。"
            f"预期：{expected_ids}，"
            f"实际：{confirm_ids}"
        )

        # 8. 确认删除
        self.click(
            self.DELETE_POST_CONFIRM_BUTTON
        )

        self.wait_invisible(
            self.DELETE_POST_CONFIRM_DIALOG
        )

        # 9. 等待并返回操作结果
        return self.wait.until(
            lambda driver: self.get_latest_post_message(),
            message="未获取到岗位批量删除结果"
        )
