
from components.ui_components import UIComponents
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    StaleElementReferenceException,
    ElementClickInterceptedException
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from pages.base_page import BasePage


class DeptPage(BasePage):
    """若依部门管理页面对象"""

    # ==========================
    # 一、页面元素定位器
    # ==========================

    # 系统管理菜单
    SYSTEM_MENU = (
        By.XPATH,
        "//div[contains(@class,'el-submenu__title')]"
        "[.//span[normalize-space()='系统管理']]"
    )

    # 部门管理菜单
    DEPT_MENU = (
        By.XPATH,
        "//li[@role='menuitem' and "
        "contains(@class,'el-menu-item')]"
        "[.//span[normalize-space()='部门管理']]"
    )

    # 部门名称查询输入框
    DEPT_NAME_INPUT = (
        By.CSS_SELECTOR,
        '.app-container > .el-form '
        'input[placeholder="请输入部门名称"]'
    )

    # 部门状态查询下拉框
    DEPT_STATUS_SELECT = (
        By.CSS_SELECTOR,
        '.app-container > .el-form '
        'input[placeholder="部门状态"]'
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

    # 顶部工具栏新增部门按钮
    ADD_DEPT_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'app-container')]"
        "/div[contains(@class,'el-row') "
        "and contains(@class,'mb8')]"
        "//button[.//span[normalize-space()='新增']]"
    )

    # ==========================
    # 新增部门表单相关定位器
    # ==========================

    # 新增部门弹窗 XPath
    ADD_DEPT_DIALOG_XPATH = (
        "//div[contains(concat(' ',"
        "normalize-space(@class),' '),"
        "' el-dialog ')]"
        "[.//span[contains(@class,'el-dialog__title') "
        "and normalize-space()='添加部门']]"
    )

    # 新增部门弹窗
    ADD_DEPT_DIALOG = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH
    )

    # 新增部门弹窗标题
    ADD_DEPT_DIALOG_TITLE = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//span[contains(@class,'el-dialog__title')]"
    )

    # 部门名称输入框
    ADD_DEPT_NAME_INPUT = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//input[@placeholder='请输入部门名称']"
    )

    # 显示排序输入框
    ADD_DEPT_ORDER_INPUT = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//div[contains(@class,'el-form-item')]"
        "[./label[normalize-space()='显示排序']]"
        "//div[contains(@class,'el-input-number')]"
        "//input"
    )

    # 负责人输入框
    ADD_DEPT_LEADER_INPUT = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//input[@placeholder='请输入负责人']"
    )

    # 联系电话输入框
    ADD_DEPT_PHONE_INPUT = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//input[@placeholder='请输入联系电话']"
    )

    # 邮箱输入框
    ADD_DEPT_EMAIL_INPUT = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//input[@placeholder='请输入邮箱']"
    )

    # 部门状态单选框组
    ADD_DEPT_STATUS_GROUP = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//div[contains(@class,'el-radio-group')]"
    )

    # 新增部门确定按钮
    ADD_DEPT_SUBMIT_BUTTON = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//div[contains(@class,'dialog-footer')]"
        "//button[contains(@class,'el-button--primary')]"
    )

    # 新增部门取消按钮
    ADD_DEPT_CANCEL_BUTTON = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//div[contains(@class,'dialog-footer')]"
        "//button[not(contains(@class,'el-button--primary'))]"
    )

    # ==========================
    # 上级部门树选择组件
    # ==========================

    # 上级部门选择框
    ADD_PARENT_DEPT_SELECT = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//div[contains(concat(' ',"
        "normalize-space(@class),' '),"
        "' vue-treeselect__control ')]"
    )

    # 上级部门搜索输入框
    ADD_PARENT_DEPT_INPUT = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//input[contains(@class,"
        "'vue-treeselect__input')]"
    )

    # 上级部门下拉菜单
    ADD_PARENT_DEPT_MENU = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//div[contains(concat(' ',"
        "normalize-space(@class),' '),"
        "' vue-treeselect__menu ')]"
    )

    # 下拉菜单中的部门选项
    PARENT_DEPT_OPTIONS = (
        By.CSS_SELECTOR,
        ".vue-treeselect__option"
    )

    # 部门选项中的名称标签
    PARENT_DEPT_OPTION_LABEL = (
        By.CSS_SELECTOR,
        "label.vue-treeselect__label"
    )

    # 当前选中的上级部门
    ADD_SELECTED_PARENT_DEPT = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//div[contains(@class,"
        "'vue-treeselect__single-value')]"
    )

    # 当前选中的部门状态
    ADD_SELECTED_DEPT_STATUS = (
        By.XPATH,
        ADD_DEPT_STATUS_GROUP[1] +
        "//label[@role='radio' "
        "and @aria-checked='true']"
        "//span[contains(@class,'el-radio__label')]"
    )

    # 新增部门普通输入框及数字输入框映射
    ADD_DEPT_FORM_INPUTS = {

        "dept_name": ADD_DEPT_NAME_INPUT,

        "order_num": ADD_DEPT_ORDER_INPUT,

        "leader": ADD_DEPT_LEADER_INPUT,

        "phone": ADD_DEPT_PHONE_INPUT,

        "email": ADD_DEPT_EMAIL_INPUT
    }

    # 展开/折叠按钮
    EXPAND_COLLAPSE_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'app-container')]"
        "//button[.//span[normalize-space()='展开/折叠']]"
    )

    # 部门列表表格
    DEPT_TABLE = (
        By.CSS_SELECTOR,
        ".app-container > .el-table"
    )

    # 部门表格数据行
    TABLE_ROWS = (
        By.CSS_SELECTOR,
        ".app-container > .el-table "
        ".el-table__body-wrapper "
        "tbody tr.el-table__row"
    )

    # 部门表格加载遮罩
    DEPT_TABLE_LOADING_MASK = (
        By.CSS_SELECTOR,
        ".app-container > .el-table "
        ".el-loading-mask"
    )

    # 部门表格无数据提示
    EMPTY_TEXT = (
        By.CSS_SELECTOR,
        ".app-container > .el-table "
        ".el-table__body-wrapper "
        ".el-table__empty-text"
    )

    # 树形表格节点展开图标
    DEPT_EXPAND_ICON = (
        By.CSS_SELECTOR,
        "td:first-child .el-table__expand-icon"
    )

    # 节点展开状态class
    DEPT_EXPANDED_CLASS = (
        "el-table__expand-icon--expanded"
    )

    # ==========================
    # 部门操作结果及修改、删除定位器
    # ==========================

    # 全局操作结果消息
    DEPT_RESULT_MESSAGE = (
        By.CSS_SELECTOR,
        ".el-message__content"
    )

    # 修改部门弹窗XPath
    EDIT_DEPT_DIALOG_XPATH = (
        "//div[contains(concat(' ',"
        "normalize-space(@class),' '),"
        "' el-dialog ')]"
        "[.//span[contains(@class,'el-dialog__title') "
        "and normalize-space()='修改部门']]"
    )

    # 修改部门弹窗
    EDIT_DEPT_DIALOG = (
        By.XPATH,
        EDIT_DEPT_DIALOG_XPATH
    )

    # 部门行内修改按钮（相对定位）
    ROW_EDIT_DEPT_BUTTON = (
        By.XPATH,
        ".//button[contains(@class,'el-button--text')]"
        "[.//span[normalize-space()='修改']]"
    )

    # 部门行内删除按钮（相对定位）
    ROW_DELETE_DEPT_BUTTON = (
        By.XPATH,
        ".//button[contains(@class,'el-button--text')]"
        "[.//span[normalize-space()='删除']]"
    )

    # 删除确认弹窗
    DELETE_DEPT_CONFIRM_DIALOG = (
        By.CSS_SELECTOR,
        ".el-message-box"
    )

    # 删除确认提示内容
    DELETE_DEPT_CONFIRM_MESSAGE = (
        By.CSS_SELECTOR,
        ".el-message-box .el-message-box__message"
    )

    # 删除确认按钮
    DELETE_DEPT_CONFIRM_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'el-message-box')]"
        "//button[contains(@class,'el-button--primary')]"
        "[.//span[normalize-space()='确定']]"
    )

    ADD_PARENT_DEPT_CLEAR = (
        By.XPATH,
        ADD_DEPT_DIALOG_XPATH +
        "//div[contains(concat(' ',"
        "normalize-space(@class),' '),"
        "' vue-treeselect__x-container ')]"
    )

    # 前端校验字段与Vue表单属性的映射
    ADD_DEPT_VALIDATION_PROPS = {
        "parent_dept": "parentId",
        "dept_name": "deptName",
        "order_num": "orderNum",
        "phone": "phone",
        "email": "email"
    }

    # 删除确认弹窗取消按钮
    DELETE_DEPT_CANCEL_BUTTON = (
        By.XPATH,
        "//div[contains(concat(' ',"
        "normalize-space(@class),' '),"
        "' el-message-box ')]"
        "//div[contains(@class,'el-message-box__btns')]"
        "//button[.//span[normalize-space()='取消']]"
    )

    # 全局警告消息
    DEPT_WARNING_MESSAGE = (
        By.CSS_SELECTOR,
        ".el-message--warning .el-message__content"
    )

    # 部门行内新增按钮（相对定位）
    ROW_ADD_DEPT_BUTTON = (
        By.XPATH,
        ".//button[contains(@class,'el-button--text')]"
        "[.//span[normalize-space()='新增']]"
    )



    # ==========================
    # 二、页面导航方法
    # ==========================

    def open_dept_management(self):
        """进入部门管理页面"""

        UIComponents(self).open_menu(
            parent_locator=self.SYSTEM_MENU,
            menu_locator=self.DEPT_MENU,
            ready_locator=self.DEPT_NAME_INPUT
        )

    def is_dept_management_page(self):
        """判断是否正常进入部门管理页面"""

        required_elements = [
            self.DEPT_NAME_INPUT,
            self.DEPT_STATUS_SELECT,
            self.SEARCH_BUTTON,
            self.RESET_BUTTON,
            self.ADD_DEPT_BUTTON,
            self.EXPAND_COLLAPSE_BUTTON,
            self.DEPT_TABLE
        ]

        return all(
            self.is_visible(locator)
            for locator in required_elements
        )

    # ==========================
    # 三、部门列表数据获取方法
    # ==========================

    def _is_dept_table_loading(self):
        """判断部门表格是否正在加载"""

        return any(
            element.is_displayed()
            for element in self.find_elements(
                self.DEPT_TABLE_LOADING_MASK
            )
        )

    def _get_dept_row_level(self, row):
        """根据数据行class属性获取部门展示层级"""

        # 1. 获取当前数据行的class属性
        classes = (
            row.get_attribute("class") or ""
        ).split()

        # 2. 定义层级class前缀
        prefix = "el-table__row--level-"

        # 3. 确认当前元素属于表格数据行
        if "el-table__row" not in classes:

            raise ValueError(
                f"当前元素不是有效的部门数据行：{classes}"
            )

        # 4. 遍历class名称
        for class_name in classes:

            if class_name.startswith(prefix):

                level = class_name[len(prefix):]

                if level.isdigit():
                    return int(level)

                # 存在层级标记，但格式不合法
                raise ValueError(
                    f"部门数据行层级格式异常：{classes}"
                )

        # 5. 没有层级标记的普通顶层数据行
        # Element UI可能不会生成level-0的class
        return 0

    def _get_dept_order_num(self, cell):
        """读取部门排序列，兼容普通文本和数字输入框"""

        # 1. 查找排序单元格中的数字输入框
        inputs = cell.find_elements(
            By.CSS_SELECTOR,
            ".el-input-number input.el-input__inner"
        )

        # 2. 如果存在数字输入框，则读取value属性
        if inputs:

            return inputs[0].get_property(
                "value"
            ).strip()

        # 3. 兼容旧版本的普通文本排序列
        return cell.text.strip()

    def _read_dept_records(self):
        """读取当前可见的部门表格数据"""

        # 1. 获取当前DOM中的部门数据行
        rows = self.find_elements(
            self.TABLE_ROWS
        )

        records = []

        # 2. 遍历所有部门数据行
        for row in rows:

            # 3. 跳过不可见的数据行
            if not row.is_displayed():
                continue

            # 4. 获取当前行中的所有单元格
            cells = row.find_elements(
                By.CSS_SELECTOR,
                "td"
            )

            # 5. 表格可能正在渲染
            if len(cells) < 5:
                return None

            # 6. 获取当前部门展示层级
            level = self._get_dept_row_level(
                row
            )

            # 7. 封装当前部门记录
            record = {
                "dept_name": cells[0].text.strip(),

                "order_num": self._get_dept_order_num(
                    cells[1]
                ),

                "status": cells[2].text.strip(),

                "create_time": cells[3].text.strip(),

                "level": level
            }

            # 8. 判断部门名称是否为空
            if not record["dept_name"]:
                return None

            records.append(record)

        return records

    def wait_for_dept_records(self):
        """等待部门列表加载并返回非空可见记录"""

        return UIComponents(self).wait_for_records(
            is_loading=self._is_dept_table_loading,
            read_records=self._read_dept_records,
            description="等待部门列表数据加载"
        )

    def get_dept_names(self):
        """获取当前可见部门的名称列表"""

        records = self.wait_for_dept_records()

        return [
            record["dept_name"]
            for record in records
        ]

    # ==========================
    # 四、部门查询业务方法
    # ==========================

    def get_dept_status_option_locator(self, status):
        """根据状态文字动态定位下拉选项"""

        # 1. 校验状态参数
        if status not in ("正常", "停用"):

            raise ValueError(
                f"不支持的部门状态：{status}"
            )

        # 2. 动态生成定位器
        return (
            By.XPATH,
            "//div[contains(concat(' ',"
            "normalize-space(@class),' '),"
            "' el-select-dropdown ')]"
            "//li[contains(concat(' ',"
            "normalize-space(@class),' '),"
            "' el-select-dropdown__item ')]"
            f"[normalize-space(.)='{status}']"
        )

    def select_dept_status(self, status):
        """选择部门查询状态"""

        option_locator = (
            self.get_dept_status_option_locator(status)
        )

        return UIComponents(self).select_single_option(
            select_locator=self.DEPT_STATUS_SELECT,
            option_locator=option_locator,
            expected_value=status
        )

    def search_depts(
            self,
            *,
            dept_name="",
            status=None
    ):
        """根据部门名称及状态查询部门"""

        # 1. 输入部门名称
        self.input_text(
            self.DEPT_NAME_INPUT,
            dept_name
        )

        # 2. 如果传入状态，
        # 则选择对应状态选项
        if status is not None:

            self.select_dept_status(status)

        # 3. 点击搜索按钮
        self.click(self.SEARCH_BUTTON)

    def reset_search(self):
        """重置部门查询条件"""

        self.click(self.RESET_BUTTON)

    def get_search_form_values(self):
        """获取当前部门查询条件"""

        return {

            "dept_name": self.get_value(
                self.DEPT_NAME_INPUT
            ),

            "status": self.get_value(
                self.DEPT_STATUS_SELECT
            )
        }

    def wait_for_empty_result(self):
        """等待部门列表进入无数据状态"""

        def check_empty(driver):

            try:

                # 1. 表格仍在加载时继续等待
                if self._is_dept_table_loading():
                    return False

                # 2. 读取当前可见部门数据
                records = self._read_dept_records()

                # 3. 获取无数据提示元素
                empty_elements = (
                    self.find_elements(
                        self.EMPTY_TEXT
                    )
                )

                # 4. 同时验证两个条件
                return (
                    records == []
                    and any(
                        element.is_displayed()
                        for element in empty_elements
                    )
                )

            except StaleElementReferenceException:

                return False

        return self.wait.until(
            check_empty,
            message="部门列表未进入预期的无数据状态"
        )

    # ==========================
    # 五、部门树展开与折叠方法
    # ==========================

    def click_expand_collapse_all(self):
        """点击全局展开/折叠按钮并等待表格重新创建"""

        # 1. 保存当前表格元素
        old_table = self.wait_visible(
            self.DEPT_TABLE
        )

        # 2. 点击展开/折叠按钮
        self.click(
            self.EXPAND_COLLAPSE_BUTTON
        )

        # 3. 等待旧表格元素失效
        self.wait.until(
            EC.staleness_of(old_table),
            message="旧部门表格未被销毁"
        )

        # 4. 等待新表格显示
        self.wait_visible(
            self.DEPT_TABLE
        )

        # 5. 等待新表格数据加载
        return self.wait_for_dept_records()

    def get_dept_row_counts(self):
        """获取部门表格的总行数、可见行数和隐藏行数"""

        def read_counts(driver):

            try:

                # 1. 等待表格完成加载
                if self._is_dept_table_loading():
                    return False

                # 2. 获取DOM中的全部数据行
                rows = self.find_elements(
                    self.TABLE_ROWS
                )

                if not rows:
                    return False

                # 3. 统计全部数据行
                total_count = len(rows)

                # 4. 统计可见数据行
                visible_count = sum(
                    1
                    for row in rows
                    if row.is_displayed()
                )

                # 5. 计算隐藏数据行数量
                hidden_count = (
                    total_count - visible_count
                )

                return {
                    "total": total_count,
                    "visible": visible_count,
                    "hidden": hidden_count
                }

            except StaleElementReferenceException:

                return False

        return self.wait.until(
            read_counts,
            message="获取部门表格数据行数量失败"
        )

    def _find_visible_dept_row(self, dept_name):
        """精确查找当前唯一可见的部门数据行"""

        # 1. 获取全部部门数据行
        rows = self.find_elements(
            self.TABLE_ROWS
        )

        matched_rows = []

        # 2. 遍历所有可见数据行
        for row in rows:

            if not row.is_displayed():
                continue

            cells = row.find_elements(
                By.CSS_SELECTOR,
                "td"
            )

            if not cells:
                continue

            # 3. 获取第一列部门名称
            actual_name = cells[0].text.strip()

            # 4. 精确匹配部门名称
            if actual_name == dept_name:

                matched_rows.append(row)

        # 5. 防止匹配到多个同名部门
        if len(matched_rows) > 1:

            raise ValueError(
                f"存在多个同名可见部门，"
                f"无法唯一定位：{dept_name}"
            )

        # 6. 返回唯一匹配的数据行
        return (
            matched_rows[0]
            if matched_rows
            else False
        )

    def _find_dept_expand_icon(self, dept_name):
        """获取指定部门的展开/折叠图标"""

        try:

            # 1. 查找目标部门所在行
            row = self._find_visible_dept_row(
                dept_name
            )

            if not row:
                return False

            # 2. 在当前部门行内查找展开图标
            icons = row.find_elements(
                *self.DEPT_EXPAND_ICON
            )

            visible_icons = [
                icon
                for icon in icons
                if icon.is_displayed()
            ]

            # 3. 确认该部门具有展开图标
            if len(visible_icons) != 1:

                raise ValueError(
                    f"部门没有唯一可见的展开图标："
                    f"{dept_name}"
                )

            return visible_icons[0]

        except StaleElementReferenceException:

            return False

    def is_dept_expanded(self, dept_name):
        """判断指定部门是否处于展开状态"""

        # 1. 等待目标部门展开图标出现
        icon = self.wait.until(
            lambda driver:
            self._find_dept_expand_icon(
                dept_name
            ),
            message=f"未找到部门展开图标：{dept_name}"
        )

        # 2. 获取图标class属性
        classes = (
            icon.get_attribute("class") or ""
        ).split()

        # 3. 判断是否包含展开状态class
        return (
            self.DEPT_EXPANDED_CLASS in classes
        )

    def set_dept_expanded(
            self,
            dept_name,
            expanded
    ):
        """将指定部门设置为目标展开状态"""

        # 1. 获取当前展开状态
        current_state = self.is_dept_expanded(
            dept_name
        )

        # 2. 如果已经是目标状态，
        # 则无需重复点击
        if current_state == expanded:

            return current_state

        # 3. 重新获取目标部门展开图标
        icon = self.wait.until(
            lambda driver:
            self._find_dept_expand_icon(
                dept_name
            )
        )

        # 4. 点击目标部门展开图标
        icon.click()

        # 5. 等待节点达到目标状态
        def check_state(driver):

            try:

                current_icon = (
                    self._find_dept_expand_icon(
                        dept_name
                    )
                )

                if not current_icon:
                    return False

                classes = (
                    current_icon.get_attribute(
                        "class"
                    ) or ""
                ).split()

                actual_state = (
                    self.DEPT_EXPANDED_CLASS
                    in classes
                )

                return actual_state == expanded

            except StaleElementReferenceException:

                return False

        self.wait.until(
            check_state,
            message=(
                f"部门展开状态未正确更新："
                f"{dept_name}，"
                f"预期状态：{expanded}"
            )
        )

        # 6. 返回实际状态
        return self.is_dept_expanded(
            dept_name
        )

    def wait_for_visible_dept_records(
            self,
            expected_names
    ):
        """等待可见部门名称及顺序符合预期"""

        expected_names = list(expected_names)

        def check_records(driver):

            try:

                # 1. 表格加载时继续等待
                if self._is_dept_table_loading():
                    return False

                # 2. 读取当前可见部门记录
                records = self._read_dept_records()

                if not records:
                    return False

                # 3. 提取当前可见部门名称
                actual_names = [
                    record["dept_name"]
                    for record in records
                ]

                # 4. 比较名称、数量及顺序
                if actual_names == expected_names:

                    return records

                return False

            except StaleElementReferenceException:

                return False

        return self.wait.until(
            check_records,
            message=(
                f"可见部门列表未达到预期状态："
                f"{expected_names}"
            )
        )

    # ==========================
    # 六、新增部门表单业务方法
    # ==========================

    def open_add_dept_dialog(self):
        """打开新增部门弹窗"""

        self.click(
            self.ADD_DEPT_BUTTON
        )

        self.wait_visible(
            self.ADD_DEPT_DIALOG
        )

    def get_add_dept_dialog_title(self):
        """获取新增部门弹窗标题"""

        return self.get_text(
            self.ADD_DEPT_DIALOG_TITLE
        )

    def wait_for_add_dept_dialog_closed(self):
        """等待新增部门弹窗关闭"""

        return self.wait_invisible(
            self.ADD_DEPT_DIALOG
        )

    def cancel_add_dept(self):
        """取消新增部门"""

        self.click(
            self.ADD_DEPT_CANCEL_BUTTON
        )

        return self.wait_for_add_dept_dialog_closed()

    def get_selected_parent_dept(self):
        """获取当前选中的上级部门名称"""

        return self.get_text(
            self.ADD_SELECTED_PARENT_DEPT
        )

    def _find_parent_dept_option(
            self,
            dept_name,
            *,
            editing=False
    ):
        """查找当前唯一可操作的上级部门选项"""

        try:

            # 1. 获取下拉菜单
            menu_locator = self.get_dept_form_locator(
                self.ADD_PARENT_DEPT_MENU,
                editing=editing
            )

            menus = self.find_elements(
                menu_locator
            )

            visible_menus = [
                menu
                for menu in menus
                if menu.is_displayed()
            ]

            if len(visible_menus) != 1:
                return False

            # 2. 获取当前菜单中的部门选项
            options = visible_menus[0].find_elements(
                *self.PARENT_DEPT_OPTIONS
            )

            matched_labels = []

            # 3. 遍历部门选项
            for option in options:

                if not option.is_displayed():
                    continue

                classes = (
                    option.get_attribute("class") or ""
                ).split()

                # 跳过禁用选项
                if (
                    "vue-treeselect__option--disabled"
                    in classes
                ):
                    continue

                # 等待搜索匹配状态生效
                if (
                    "vue-treeselect__option--matched"
                    not in classes
                ):
                    continue

                # 4. 获取部门名称标签
                labels = option.find_elements(
                    *self.PARENT_DEPT_OPTION_LABEL
                )

                for label in labels:

                    if (
                        label.is_displayed()
                        and label.text.strip() == dept_name
                    ):

                        matched_labels.append(label)

            # 5. 检查匹配结果唯一性
            if len(matched_labels) > 1:

                raise ValueError(
                    f"存在多个同名上级部门：{dept_name}"
                )

            return (
                matched_labels[0]
                if matched_labels
                else False
            )

        except StaleElementReferenceException:

            return False

    def select_parent_dept(
            self,
            dept_name,
            *,
            editing=False
    ):
        """选择新增或修改表单中的上级部门"""

        if not dept_name or not dept_name.strip():
            raise ValueError("上级部门名称不能为空")

        # 1. 根据业务场景获取定位器
        select_locator = self.get_dept_form_locator(
            self.ADD_PARENT_DEPT_SELECT,
            editing=editing
        )

        input_locator = self.get_dept_form_locator(
            self.ADD_PARENT_DEPT_INPUT,
            editing=editing
        )

        menu_locator = self.get_dept_form_locator(
            self.ADD_PARENT_DEPT_MENU,
            editing=editing
        )

        selected_locator = self.get_dept_form_locator(
            self.ADD_SELECTED_PARENT_DEPT,
            editing=editing
        )

        # 2. 打开上级部门下拉框
        self.click(select_locator)

        self.wait_visible(menu_locator)

        # 3. 输入搜索关键词
        self.input_text(
            input_locator,
            dept_name
        )

        # 4. 等待并点击目标部门
        def click_parent_option(driver):

            try:

                label = self._find_parent_dept_option(
                    dept_name,
                    editing=editing
                )

                if not label:
                    return False

                label.click()

                return True

            except (
                StaleElementReferenceException,
                ElementClickInterceptedException
            ):

                return False

        self.wait.until(
            click_parent_option,
            message=f"无法选择上级部门：{dept_name}"
        )

        # 5. 等待下拉菜单关闭
        self.wait_invisible(menu_locator)

        # 6. 等待实际选中值正确更新
        def check_selected(driver):

            try:

                elements = self.find_elements(
                    selected_locator
                )

                return any(
                    element.is_displayed()
                    and element.text.strip() == dept_name
                    for element in elements
                )

            except StaleElementReferenceException:

                return False

        return self.wait.until(
            check_selected,
            message=f"上级部门选择异常：{dept_name}"
        )

    def get_add_dept_status_locator(self, status):
        """根据状态文字定位新增部门单选框"""

        if status not in ("正常", "停用"):

            raise ValueError(
                f"不支持的部门状态：{status}"
            )

        return (
            By.XPATH,
            self.ADD_DEPT_STATUS_GROUP[1] +
            "//label[@role='radio']"
            "[not(@aria-disabled='true')]"
            "[.//span[contains(@class,'el-radio__label') "
            f"and normalize-space()='{status}']]"
        )

    def get_selected_dept_status(self):
        """获取新增部门当前选中的状态"""

        return self.get_text(
            self.ADD_SELECTED_DEPT_STATUS
        )

    def select_add_dept_status(
            self,
            status,
            *,
            editing=False
    ):
        """设置新增或修改部门的状态"""

        # 1. 获取目标状态定位器
        add_locator = (
            self.get_add_dept_status_locator(status)
        )

        locator = self.get_dept_form_locator(
            add_locator,
            editing=editing
        )

        # 2. 获取当前选中状态定位器
        selected_locator = (
            self.get_dept_form_locator(
                self.ADD_SELECTED_DEPT_STATUS,
                editing=editing
            )
        )

        # 3. 已经处于目标状态时不重复操作
        if self.get_text(selected_locator) == status:

            return True

        # 4. 点击目标状态
        self.click(locator)

        # 5. 等待目标状态被选中
        target_selected_locator = (
            By.XPATH,
            locator[1] +
            "[@aria-checked='true']"
        )

        self.wait_visible(
            target_selected_locator
        )

        return True

    def input_dept_order_num(
            self,
            order_num,
            *,
            editing=False
    ):
        """填写新增或修改部门的显示排序"""

        expected_value = str(order_num)

        # 1. 获取对应表单中的排序定位器
        locator = self.get_dept_form_locator(
            self.ADD_DEPT_ORDER_INPUT,
            editing=editing
        )

        # 2. 获取排序输入框
        element = self.wait_visible(locator)

        # 3. 替换原有数字
        element.send_keys(
            Keys.CONTROL,
            "a"
        )

        element.send_keys(expected_value)

        # 4. 触发失焦
        element.send_keys(Keys.TAB)

        # 5. 等待排序值更新
        def check_order_num(driver):

            try:

                current_input = driver.find_element(
                    *locator
                )

                return (
                    current_input.get_property("value")
                    == expected_value
                )

            except StaleElementReferenceException:

                return False

        return self.wait.until(
            check_order_num,
            message=(
                f"部门显示排序填写异常："
                f"{expected_value}"
            )
        )

    def fill_dept_form(
            self,
            *,
            parent_dept,
            dept_name,
            order_num,
            leader="",
            phone="",
            email="",
            status="正常",
            editing=False,
            keep_parent=False
    ):
        """统一填写新增或修改部门表单"""

        # 1. 行内新增：保留系统默认上级部门
        if keep_parent:

            if editing:
                raise ValueError(
                    "keep_parent仅用于行内新增场景"
                )

            self.wait_for_add_parent_dept(
                parent_dept
            )

        # 2. 修改场景：判断是否需要切换上级部门
        elif editing:

            selected_locator = (
                self.get_dept_form_locator(
                    self.ADD_SELECTED_PARENT_DEPT,
                    editing=True
                )
            )

            current_parent = self.get_text(
                selected_locator
            )

            if current_parent != parent_dept:
                self.select_parent_dept(
                    parent_dept,
                    editing=True
                )

        # 3. 普通新增场景
        else:

            self.select_parent_dept(
                parent_dept
            )

        # 4. 整理普通输入框数据
        values = {
            "dept_name": dept_name,
            "leader": leader,
            "phone": phone,
            "email": email
        }

        # 5. 填写普通输入框
        for field, value in values.items():
            locator = self.get_dept_form_locator(
                self.ADD_DEPT_FORM_INPUTS[field],
                editing=editing
            )

            self.input_text(
                locator,
                value
            )

        # 6. 填写显示排序
        self.input_dept_order_num(
            order_num,
            editing=editing
        )

        # 7. 设置部门状态
        self.select_add_dept_status(
            status,
            editing=editing
        )

    def fill_add_dept_form(self, **dept_data):
        """填写新增部门表单"""

        return self.fill_dept_form(
            **dept_data
        )

    def fill_edit_dept_form(self, **dept_data):
        """填写修改部门表单"""

        return self.fill_dept_form(
            **dept_data,
            editing=True
        )

    def get_add_dept_form_values(self):
        """获取新增部门完整表单的实际数据"""

        self.wait_visible(
            self.ADD_DEPT_DIALOG
        )

        # 1. 获取普通输入框与数字输入框的值
        values = {

            field: self.get_value(locator)

            for field, locator
            in self.ADD_DEPT_FORM_INPUTS.items()
        }

        # 2. 获取当前选中的上级部门
        values["parent_dept"] = (
            self.get_selected_parent_dept()
        )

        # 3. 获取当前选中的部门状态
        values["status"] = (
            self.get_selected_dept_status()
        )

        return values

    # ==========================
    # 七、部门新增业务方法
    # ==========================

    def get_latest_dept_message(self):
        """获取最新的可见部门操作结果消息"""

        return UIComponents(self).get_latest_message(
            self.DEPT_RESULT_MESSAGE
        )

    def click_add_dept_submit(self):
        """仅点击新增部门确定按钮"""

        self.click(
            self.ADD_DEPT_SUBMIT_BUTTON
        )

    def submit_add_dept(self):
        """提交新增部门并返回操作结果"""

        # 1. 等待之前的消息消失
        self.wait.until(
            lambda driver:
            not self.get_latest_dept_message()
        )

        # 2. 点击新增部门确定按钮
        self.click_add_dept_submit()

        # 3. 等待本次新增操作结果
        return self.wait.until(
            lambda driver:
            self.get_latest_dept_message(),
            message="未获取到新增部门结果消息"
        )

    def add_dept(self, dept_data):
        """完整新增部门业务流程"""

        # 1. 打开新增部门弹窗
        self.open_add_dept_dialog()

        # 2. 填写完整部门表单
        self.fill_add_dept_form(
            **dept_data
        )

        # 3. 提交新增部门
        return self.submit_add_dept()

    # ==========================
    # 八、部门精确查找方法
    # ==========================

    def load_full_dept_records(self):
        """刷新页面并获取完整展开的部门树"""

        # 1. 刷新页面，清除原有查询条件
        self.driver.refresh()

        # 2. 等待部门管理页面重新加载
        self.wait_visible(
            self.DEPT_NAME_INPUT
        )

        # 3. 等待部门列表数据
        records = self.wait_for_dept_records()

        # 4. 确认查询条件全部清空
        search_values = (
            self.get_search_form_values()
        )

        if search_values != {
            "dept_name": "",
            "status": ""
        }:

            raise RuntimeError(
                f"部门查询条件未恢复：{search_values}"
            )

        # 5. 确认部门树完整展开
        counts = self.get_dept_row_counts()

        if (
            counts["hidden"] != 0
            or counts["total"] != len(records)
        ):

            raise RuntimeError(
                f"无法获取完整部门树：{counts}"
            )

        return records

    def get_dept_context(
            self,
            records,
            dept_name
    ):
        """根据完整部门树获取指定部门的上下文信息"""

        # 1. 获取所有名称完全匹配的记录索引
        matched_indexes = [

            index

            for index, record
            in enumerate(records)

            if record["dept_name"] == dept_name
        ]

        # 2. 部门不存在
        if not matched_indexes:
            return None

        # 3. 部门名称必须唯一
        if len(matched_indexes) != 1:

            raise ValueError(
                f"存在多个同名部门，无法唯一识别："
                f"{dept_name}"
            )

        # 4. 获取目标部门及其层级
        target_index = matched_indexes[0]

        target_record = records[target_index]

        target_level = target_record["level"]

        # 5. 向前查找直接父部门
        parent_record = None

        if target_level > 0:

            for index in range(
                target_index - 1,
                -1,
                -1
            ):

                candidate = records[index]

                if candidate["level"] < target_level:

                    if (
                        candidate["level"]
                        != target_level - 1
                    ):

                        raise ValueError(
                            f"部门树层级异常："
                            f"{target_record}"
                        )

                    parent_record = candidate

                    break

            if parent_record is None:

                raise ValueError(
                    f"未找到部门的直接父节点："
                    f"{dept_name}"
                )

        # 6. 判断目标部门是否具有子部门
        has_children = (

            target_index + 1 < len(records)

            and records[target_index + 1]["level"]
            > target_level
        )

        # 7. 返回完整部门上下文
        return {

            "record": target_record,

            "parent": parent_record,

            "has_children": has_children
        }

    def find_dept_by_name(self, dept_name):
        """重新加载完整部门树并精确查找部门"""

        records = self.load_full_dept_records()

        return self.get_dept_context(
            records,
            dept_name
        )

    # ==========================
    # 九、部门行内操作与详情回读
    # ==========================

    def _click_dept_row_action(
            self,
            dept_name,
            button_locator
    ):
        """点击指定部门数据行中的操作按钮"""

        def click_button(driver):

            try:

                # 1. 精确查找目标部门所在行
                row = self._find_visible_dept_row(
                    dept_name
                )

                if not row:
                    return False

                # 2. 在目标部门行内部查找按钮
                buttons = row.find_elements(
                    *button_locator
                )

                visible_buttons = [

                    button

                    for button in buttons

                    if button.is_displayed()
                    and button.is_enabled()
                ]

                # 3. 确保按钮唯一
                if len(visible_buttons) != 1:
                    return False

                # 4. 点击目标按钮
                visible_buttons[0].click()

                return True

            except (
                StaleElementReferenceException,
                ElementClickInterceptedException
            ):

                return False

        return self.wait.until(
            click_button,
            message=f"无法执行部门行内操作：{dept_name}"
        )

    def open_edit_dept_dialog(
            self,
            dept_name,
            *,
            parent_name=None
    ):
        """打开指定部门的修改弹窗"""

        if parent_name is None:

            # 兼容之前名称全局唯一的场景
            self._click_dept_row_action(
                dept_name,
                self.ROW_EDIT_DEPT_BUTTON
            )

        else:

            # 支持指定父部门作用域
            self._click_scoped_dept_row_action(
                dept_name,
                parent_name,
                self.ROW_EDIT_DEPT_BUTTON
            )

        self.wait_visible(
            self.EDIT_DEPT_DIALOG
        )

    def get_dept_form_locator(
            self,
            add_locator,
            *,
            editing=False
    ):
        """根据业务场景获取部门表单定位器"""

        # 1. 新增场景直接返回原定位器
        if not editing:

            return add_locator

        # 2. 拆分定位器
        by, xpath = add_locator

        # 3. 验证定位器属于新增部门弹窗
        if (
            by != By.XPATH

            or not xpath.startswith(
                self.ADD_DEPT_DIALOG_XPATH
            )
        ):

            raise ValueError(
                f"不支持转换的部门定位器："
                f"{add_locator}"
            )

        # 4. 获取弹窗内部相对定位表达式
        relative_xpath = xpath[
            len(self.ADD_DEPT_DIALOG_XPATH):
        ]

        # 5. 切换为修改部门弹窗作用域
        return (
            By.XPATH,

            self.EDIT_DEPT_DIALOG_XPATH
            + relative_xpath
        )

    def get_edit_dept_form_values(self):
        """获取修改部门弹窗中的实际表单数据"""

        self.wait_visible(
            self.EDIT_DEPT_DIALOG
        )

        # 1. 读取普通输入框及数字输入框
        values = {

            field: self.get_value(
                self.get_dept_form_locator(
                    locator,
                    editing=True
                )
            )

            for field, locator
            in self.ADD_DEPT_FORM_INPUTS.items()
        }

        # 2. 获取上级部门定位器
        parent_locator = (
            self.get_dept_form_locator(
                self.ADD_SELECTED_PARENT_DEPT,
                editing=True
            )
        )

        # 3. 等待上级部门名称正确加载
        def read_parent_name(driver):

            try:

                elements = driver.find_elements(
                    *parent_locator
                )

                for element in elements:

                    if not element.is_displayed():
                        continue

                    name = element.text.strip()

                    if (
                        name
                        and not name.endswith("(unknown)")
                    ):

                        return name

                return False

            except StaleElementReferenceException:

                return False

        values["parent_dept"] = self.wait.until(
            read_parent_name,
            message="修改弹窗上级部门名称未加载完成"
        )

        # 4. 获取部门状态
        values["status"] = self.get_text(
            self.get_dept_form_locator(
                self.ADD_SELECTED_DEPT_STATUS,
                editing=True
            )
        )

        return values

    def cancel_edit_dept(self):
        """取消修改部门并等待弹窗关闭"""

        cancel_locator = (
            self.get_dept_form_locator(
                self.ADD_DEPT_CANCEL_BUTTON,
                editing=True
            )
        )

        self.click(cancel_locator)

        return self.wait_invisible(
            self.EDIT_DEPT_DIALOG
        )

    # ==========================
    # 十、测试部门安全删除
    # ==========================

    def delete_test_dept(
            self,
            dept_data,
            *,
            allow_same_name=False
    ):
        """安全删除本次测试创建的指定部门"""

        dept_name = dept_data["dept_name"]
        parent_name = dept_data["parent_dept"]
        expected_leader = dept_data["leader"]

        # 1. 测试数据命名安全检查
        if not dept_name.startswith("auto_dept_"):

            raise ValueError(
                f"禁止删除非测试部门：{dept_name}"
            )

        if not expected_leader.startswith("auto_"):

            raise ValueError(
                "缺少测试负责人身份标识"
            )

        # 2. 重新加载完整部门树
        records = self.load_full_dept_records()

        name_matches = [
            record
            for record in records
            if record["dept_name"] == dept_name
        ]

        if not name_matches:
            return False

        # 3. 默认仍然要求部门名称全局唯一
        if not allow_same_name and len(name_matches) != 1:

            raise RuntimeError(
                f"测试部门名称不唯一，停止删除："
                f"{dept_name}"
            )

        # 4. 在父部门作用域内查找
        context = self.get_scoped_dept_context(
            records,
            dept_name,
            parent_name
        )

        if context is None:

            if allow_same_name:
                return False

            raise RuntimeError(
                f"测试部门上级关系异常："
                f"{parent_name}/{dept_name}"
            )

        # 5. 禁止删除存在下级部门的节点
        if context["has_children"]:

            raise RuntimeError(
                f"测试部门存在下级部门：{dept_name}"
            )

        # 6. 打开目标部门详情
        self.open_edit_dept_dialog(
            dept_name,
            parent_name=parent_name
        )

        try:

            actual_values = (
                self.get_edit_dept_form_values()
            )

            # 核对本次测试专属身份
            if (
                actual_values["dept_name"] != dept_name

                or actual_values["parent_dept"] != parent_name

                or actual_values["leader"] != expected_leader
            ):

                raise RuntimeError(
                    f"测试部门身份核对失败："
                    f"{actual_values}"
                )

        finally:

            self.cancel_edit_dept()

        # 7. 点击指定作用域内的删除按钮
        self._click_scoped_dept_row_action(
            dept_name,
            parent_name,
            self.ROW_DELETE_DEPT_BUTTON,
            expected_record=context["record"],
            require_leaf=True
        )

        # 8. 等待并核对删除确认提示
        self.wait_visible(
            self.DELETE_DEPT_CONFIRM_DIALOG
        )

        confirm_message = self.get_text(
            self.DELETE_DEPT_CONFIRM_MESSAGE
        )

        expected_message = (
            f'是否确认删除名称为"{dept_name}"的数据项？'
        )

        if confirm_message != expected_message:

            raise RuntimeError(
                f"删除确认提示异常：{confirm_message}"
            )

        # 9. 确保没有旧消息干扰
        self.wait.until(
            lambda driver:
            not self.get_latest_dept_message()
        )

        # 10. 确认删除
        self.click(
            self.DELETE_DEPT_CONFIRM_BUTTON
        )

        self.wait_invisible(
            self.DELETE_DEPT_CONFIRM_DIALOG
        )

        message = self.wait.until(
            lambda driver:
            self.get_latest_dept_message(),
            message=f"未获取到部门删除结果：{dept_name}"
        )

        assert message == "删除成功", (
            f"测试部门删除失败：{message}"
        )

        # 11. 验证指定父部门下目标数据消失
        current_records = (
            self.load_full_dept_records()
        )

        assert self.get_scoped_dept_context(
            current_records,
            dept_name,
            parent_name
        ) is None, "删除后测试部门仍然存在"

        # 12. 全局唯一场景额外验证名称不存在
        if not allow_same_name:

            assert not any(
                record["dept_name"] == dept_name
                for record in current_records
            ), "删除后仍存在同名部门"

        return True

    # ==========================
    # 十一、部门新增异常校验
    # ==========================

    def get_dept_form_error_locator(self, field):
        """根据字段动态定位新增部门错误提示"""

        # 1. 检查是否支持该字段
        if field not in self.ADD_DEPT_VALIDATION_PROPS:

            raise ValueError(
                f"不支持的部门校验字段：{field}"
            )

        # 2. 获取对应的表单属性
        prop = self.ADD_DEPT_VALIDATION_PROPS[field]

        # 3. 定位对应表单项中的错误提示
        return (
            By.XPATH,
            self.ADD_DEPT_DIALOG_XPATH +
            "//label[contains(@class,'el-form-item__label')]"
            f"[@for='{prop}']"
            "/ancestor::div[contains(concat(' ',"
            "normalize-space(@class),' '),"
            "' el-form-item ')][1]"
            "//div[contains(@class,'el-form-item__error')]"
        )

    def get_dept_form_error(self, field):
        """获取指定部门字段的校验错误"""

        locator = self.get_dept_form_error_locator(
            field
        )

        return self.get_text(locator)

    def is_add_dept_dialog_visible(self):
        """判断新增部门弹窗是否仍然显示"""

        return self.is_visible(
            self.ADD_DEPT_DIALOG
        )

    def clear_parent_dept(self):
        """清除已选中的上级部门"""

        # 1. 点击清除按钮
        self.click(
            self.ADD_PARENT_DEPT_CLEAR
        )

        # 2. 等待原有选中值消失
        self.wait_invisible(
            self.ADD_SELECTED_PARENT_DEPT
        )

        # 3. 点击其他字段，结束组件交互
        self.click(
            self.ADD_DEPT_NAME_INPUT
        )

        # 4. 再次确认没有选中部门
        return self.wait_invisible(
            self.ADD_SELECTED_PARENT_DEPT
        )

    def clear_add_dept_field(self, field):
        """清空指定新增部门输入框"""

        if field not in self.ADD_DEPT_FORM_INPUTS:

            raise ValueError(
                f"不支持清空的部门字段：{field}"
            )

        locator = self.ADD_DEPT_FORM_INPUTS[field]

        # 1. 获取目标输入框
        element = self.wait_visible(locator)

        # 2. 全选原有内容
        element.send_keys(
            Keys.CONTROL,
            "a"
        )

        # 3. 删除原有内容
        element.send_keys(
            Keys.BACKSPACE
        )

        # 4. 触发失焦及组件值更新
        element.send_keys(
            Keys.TAB
        )

        # 5. 验证输入框确实为空
        return self.wait.until(
            lambda driver:
            self.get_value(locator) == "",
            message=f"部门字段未成功清空：{field}"
        )

    def set_invalid_dept_field(
            self,
            field,
            invalid_value
    ):
        """设置指定部门字段的异常数据"""

        # 1. 上级部门清空
        if field == "parent_dept":

            if invalid_value != "":

                raise ValueError(
                    "当前仅支持清空上级部门"
                )

            return self.clear_parent_dept()

        # 2. 校验普通输入字段
        if field not in self.ADD_DEPT_FORM_INPUTS:

            raise ValueError(
                f"不支持的异常字段：{field}"
            )

        # 3. 空值场景
        if invalid_value == "":

            return self.clear_add_dept_field(
                field
            )

        # 4. 非空异常数据场景
        locator = self.ADD_DEPT_FORM_INPUTS[field]

        self.input_text(
            locator,
            invalid_value
        )

        # 5. 确认异常数据确实输入成功
        return self.wait.until(
            lambda driver:
            self.get_value(locator) == invalid_value,
            message=f"异常数据填写失败：{field}"
        )

    def get_scoped_dept_context(
            self,
            records,
            dept_name,
            parent_name
    ):
        """在指定父部门作用域内精确查找部门"""

        # 1. 确保父部门名称不存在歧义
        parent_matches = [
            record
            for record in records
            if record["dept_name"] == parent_name
        ]

        if len(parent_matches) > 1:

            raise ValueError(
                f"父部门名称不唯一：{parent_name}"
            )

        if not parent_matches:
            return None

        # 2. 保存当前部门的祖先路径
        ancestors = []

        matched_contexts = []

        # 3. 遍历完整树形表格
        for index, record in enumerate(records):

            level = record["level"]

            # 移除不再属于当前节点的祖先
            while (
                ancestors
                and ancestors[-1]["level"] >= level
            ):

                ancestors.pop()

            # 当前路径的最后一个节点就是直接父部门
            parent = (
                ancestors[-1]
                if ancestors
                else None
            )

            # 检查树形层级是否合法
            if (
                level > 0
                and (
                    parent is None
                    or parent["level"] != level - 1
                )
            ):

                raise ValueError(
                    f"部门树层级异常：{record}"
                )

            # 4. 同时匹配部门名称与直接父部门
            if (
                record["dept_name"] == dept_name

                and parent is not None

                and parent["dept_name"] == parent_name
            ):

                has_children = (
                    index + 1 < len(records)
                    and records[index + 1]["level"] > level
                )

                matched_contexts.append({
                    "record": record,
                    "parent": parent,
                    "has_children": has_children,
                    "row_index": index
                })

            # 5. 将当前部门加入祖先路径
            ancestors.append(record)

        # 6. 同一父部门下仍然存在重复名称
        if len(matched_contexts) > 1:

            raise ValueError(
                f"同一父部门下存在多个同名部门，"
                f"停止定位：{parent_name}/{dept_name}"
            )

        return (
            matched_contexts[0]
            if matched_contexts
            else None
        )

    def _click_scoped_dept_row_action(
            self,
            dept_name,
            parent_name,
            button_locator,
            *,
            expected_record=None,
            require_leaf=False
    ):
        """在指定父部门下执行唯一部门行操作"""

        # 1. 重新加载完整部门树
        records = self.load_full_dept_records()

        # 2. 确定目标部门身份
        context = self.get_scoped_dept_context(
            records,
            dept_name,
            parent_name
        )

        if context is None:

            raise RuntimeError(
                f"未找到目标部门："
                f"{parent_name}/{dept_name}"
            )

        # 3. 可选的业务数据核对
        if (
            expected_record is not None
            and context["record"] != expected_record
        ):

            raise RuntimeError(
                f"目标部门记录发生变化：{context}"
            )

        # 4. 删除前必须确认目标为叶子部门
        if require_leaf and context["has_children"]:

            raise RuntimeError(
                f"目标部门存在下级部门：{dept_name}"
            )

        # 5. 获取当前全部可见数据行
        rows = [
            row
            for row in self.find_elements(self.TABLE_ROWS)
            if row.is_displayed()
        ]

        # 6. 确认数据行与记录列表一致
        row_identities = []

        for row in rows:

            cells = row.find_elements(
                By.CSS_SELECTOR,
                "td"
            )

            row_identities.append((
                cells[0].text.strip(),
                self._get_dept_row_level(row)
            ))

        record_identities = [
            (record["dept_name"], record["level"])
            for record in records
        ]

        if row_identities != record_identities:

            raise RuntimeError(
                "部门表格数据发生变化，停止行内操作"
            )

        # 7. 根据作用域查找结果获取目标行
        row = rows[context["row_index"]]

        buttons = row.find_elements(
            *button_locator
        )

        visible_buttons = [
            button
            for button in buttons
            if button.is_displayed()
            and button.is_enabled()
        ]

        if len(visible_buttons) != 1:

            raise RuntimeError(
                f"无法唯一定位部门操作按钮：{dept_name}"
            )

        # 8. 执行目标行操作
        visible_buttons[0].click()

    # ==========================
    # 十二、部门修改业务方法
    # ==========================

    def click_edit_dept_submit(self):
        """点击修改部门确定按钮"""

        locator = self.get_dept_form_locator(
            self.ADD_DEPT_SUBMIT_BUTTON,
            editing=True
        )

        self.click(locator)

    def submit_edit_dept(self):
        """提交修改部门并获取操作结果"""

        # 1. 等待旧消息消失
        self.wait.until(
            lambda driver:
            not self.get_latest_dept_message(),
            message="修改部门前旧消息未消失"
        )

        # 2. 点击确定
        self.click_edit_dept_submit()

        # 3. 等待修改结果
        return self.wait.until(
            lambda driver:
            self.get_latest_dept_message(),
            message="未获取到修改部门结果消息"
        )

    def wait_for_edit_dept_dialog_closed(self):
        """等待修改部门弹窗关闭"""

        return self.wait_invisible(
            self.EDIT_DEPT_DIALOG
        )

    # ==========================
    # 十三、部门删除业务方法
    # ==========================

    def get_delete_dept_confirm_message(self):
        """获取部门删除确认提示"""

        self.wait_visible(
            self.DELETE_DEPT_CONFIRM_DIALOG
        )

        return self.get_text(
            self.DELETE_DEPT_CONFIRM_MESSAGE
        )

    def open_delete_dept_dialog(
            self,
            dept_data,
            *,
            expected_child_name=None
    ):
        """核对测试部门身份并打开删除确认弹窗"""

        dept_name = dept_data["dept_name"]

        parent_name = dept_data["parent_dept"]

        # 1. 测试数据安全检查
        if not dept_name.startswith("auto_dept_"):

            raise ValueError(
                f"禁止操作非测试部门：{dept_name}"
            )

        if not dept_data["leader"].startswith("auto_"):

            raise ValueError(
                "缺少测试部门负责人身份标识"
            )

        # 2. 获取完整部门树
        records = self.load_full_dept_records()

        # 3. 确认部门名称全局唯一
        context = self.get_dept_context(
            records,
            dept_name
        )

        if context is None:

            raise RuntimeError(
                f"未找到待删除部门：{dept_name}"
            )

        # 4. 核对直接父部门
        parent = context["parent"]

        if (
            parent is None
            or parent["dept_name"] != parent_name
        ):

            raise RuntimeError(
                f"待删除部门上级关系异常：{context}"
            )

        # 5. 获取带作用域的部门上下文
        scoped_context = self.get_scoped_dept_context(
            records,
            dept_name,
            parent_name
        )

        if scoped_context is None:

            raise RuntimeError(
                f"无法确认待删除部门身份：{dept_name}"
            )

        # 6. 根据测试场景检查子部门依赖
        if expected_child_name is None:

            # 正常删除与取消删除只允许操作叶子部门
            if context["has_children"]:

                raise RuntimeError(
                    f"目标部门存在子部门：{dept_name}"
                )

        else:

            # 父部门删除限制测试
            if not expected_child_name.startswith(
                "auto_dept_"
            ):

                raise ValueError(
                    "子部门必须是自动化测试部门"
                )

            # 获取目标部门的全部后代
            start_index = scoped_context["row_index"]

            parent_level = context["record"]["level"]

            end_index = start_index + 1

            while (
                end_index < len(records)
                and records[end_index]["level"]
                > parent_level
            ):

                end_index += 1

            descendants = records[
                start_index + 1:end_index
            ]

            # 本节只允许一个已知的测试子部门
            if (
                len(descendants) != 1

                or descendants[0]["dept_name"]
                != expected_child_name

                or descendants[0]["level"]
                != parent_level + 1
            ):

                raise RuntimeError(
                    f"父部门下存在非预期数据："
                    f"{descendants}"
                )

        # 7. 打开详情并核对完整测试数据
        self.open_edit_dept_dialog(
            dept_name,
            parent_name=parent_name
        )

        try:

            actual_values = (
                self.get_edit_dept_form_values()
            )

            if actual_values != dept_data:

                raise RuntimeError(
                    f"待删除部门身份核对失败，"
                    f"预期：{dept_data}，"
                    f"实际：{actual_values}"
                )

        finally:

            self.cancel_edit_dept()

        # 8. 点击目标部门行内删除按钮
        self._click_scoped_dept_row_action(
            dept_name,
            parent_name,
            self.ROW_DELETE_DEPT_BUTTON,
            expected_record=context["record"],
            require_leaf=(
                expected_child_name is None
            )
        )

        # 9. 等待并核对确认弹窗
        confirm_message = (
            self.get_delete_dept_confirm_message()
        )

        expected_message = (
            f'是否确认删除名称为"{dept_name}"的数据项？'
        )

        if confirm_message != expected_message:

            raise RuntimeError(
                f"删除确认提示异常：{confirm_message}"
            )

        return confirm_message

    def confirm_delete_dept(self, dept_name):
        """确认删除部门并返回实际操作消息"""

        # 1. 等待之前的操作消息消失
        self.wait.until(
            lambda driver:
            not self.get_latest_dept_message(),
            message="删除部门前旧消息未消失"
        )

        # 2. 再次核对当前确认弹窗内容
        actual_message = (
            self.get_delete_dept_confirm_message()
        )

        expected_message = (
            f'是否确认删除名称为"{dept_name}"的数据项？'
        )

        if actual_message != expected_message:

            raise RuntimeError(
                f"删除目标核对失败：{actual_message}"
            )

        # 3. 点击确定
        self.click(
            self.DELETE_DEPT_CONFIRM_BUTTON
        )

        # 4. 等待本次删除结果消息
        message = self.wait.until(
            lambda driver:
            self.get_latest_dept_message(),
            message=f"未获取到部门删除结果：{dept_name}"
        )

        # 5. 等待确认弹窗关闭
        self.wait_invisible(
            self.DELETE_DEPT_CONFIRM_DIALOG
        )

        return message

    def cancel_delete_dept(self):
        """取消删除部门并等待确认弹窗关闭"""

        self.click(
            self.DELETE_DEPT_CANCEL_BUTTON
        )

        return self.wait_invisible(
            self.DELETE_DEPT_CONFIRM_DIALOG
        )

    # ==========================
    # 十四、父子部门综合业务方法
    # ==========================

    def wait_for_add_parent_dept(self, expected_name):
        """等待新增表单的默认上级部门正确回显"""

        def check_parent(driver):

            try:

                elements = driver.find_elements(
                    *self.ADD_SELECTED_PARENT_DEPT
                )

                names = [
                    element.text.strip()
                    for element in elements
                    if element.is_displayed()
                ]

                if names == [expected_name]:

                    return names[0]

                return False

            except StaleElementReferenceException:

                return False

        return self.wait.until(
            check_parent,
            message=(
                f"新增部门默认上级部门回显异常："
                f"{expected_name}"
            )
        )

    def open_add_child_dept_dialog(self, parent_name):
        """通过指定父部门的行内新增按钮创建子部门"""

        # 1. 获取完整部门树
        records = self.load_full_dept_records()

        # 2. 精确识别父部门
        context = self.get_dept_context(
            records,
            parent_name
        )

        if context is None:

            raise RuntimeError(
                f"未找到上级部门：{parent_name}"
            )

        # 3. 确认父部门处于正常状态
        if context["record"]["status"] != "正常":

            raise RuntimeError(
                f"上级部门不是正常状态：{parent_name}"
            )

        # 4. 点击指定部门行内新增按钮
        self._click_dept_row_action(
            parent_name,
            self.ROW_ADD_DEPT_BUTTON
        )

        # 5. 等待新增弹窗显示
        self.wait_visible(
            self.ADD_DEPT_DIALOG
        )

        # 6. 验证默认上级部门
        return self.wait_for_add_parent_dept(
            parent_name
        )