from components.ui_components import UIComponents
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException
)

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

class RolePage(BasePage):
    """若依角色管理页面对象"""

    # ==========================
    # 一、页面元素定位器
    # ==========================

    # 系统管理菜单
    SYSTEM_MENU = (
        By.XPATH,
        "//div[contains(@class,'el-submenu__title')]"
        "[.//span[normalize-space()='系统管理']]"
    )

    # 角色管理菜单
    ROLE_MENU = (
        By.XPATH,
        "//li[@role='menuitem' and "
        "contains(@class,'el-menu-item')]"
        "[.//span[normalize-space()='角色管理']]"
    )

    # 角色名称输入框
    ROLE_NAME_INPUT = (
        By.CSS_SELECTOR,
        '.app-container > .el-form '
        'input[placeholder="请输入角色名称"]'
    )

    # 权限字符输入框
    ROLE_KEY_INPUT = (
        By.CSS_SELECTOR,
        '.app-container > .el-form '
        'input[placeholder="请输入权限字符"]'
    )

    # 状态下拉框
    ROLE_STATUS_SELECT = (
        By.XPATH,
        "//div[contains(@class,'app-container')]"
        "//form[contains(@class,'el-form')]"
        "//div[contains(@class,'el-form-item')]"
        "[.//label[normalize-space()='状态']]"
        "//div[contains(@class,'el-select')]"
    )

    # 开始日期
    START_DATE_INPUT = (
        By.CSS_SELECTOR,
        '.app-container > .el-form '
        'input[placeholder="开始日期"]'
    )

    # 结束日期
    END_DATE_INPUT = (
        By.CSS_SELECTOR,
        '.app-container > .el-form '
        'input[placeholder="结束日期"]'
    )

    # 搜索按钮
    SEARCH_BUTTON = (
        By.XPATH,
        "//button[.//span[normalize-space()='搜索']]"
    )

    # 重置按钮
    RESET_BUTTON = (
        By.XPATH,
        "//button[.//span[normalize-space()='重置']]"
    )

    # 角色表格数据行
    TABLE_ROWS = (
        By.CSS_SELECTOR,
        ".app-container .el-table__body-wrapper "
        "tbody tr.el-table__row"
    )

    # 角色名称列表
    TABLE_ROLE_NAMES = (
        By.CSS_SELECTOR,
        ".app-container .el-table__body-wrapper "
        "tbody tr.el-table__row td:nth-child(3) .cell"
    )

    # 表格无数据提示
    EMPTY_TEXT = (
        By.CSS_SELECTOR,
        ".app-container .el-table__empty-text"
    )

    # 角色列表加载遮罩
    ROLE_TABLE_LOADING_MASK = (
        By.CSS_SELECTOR,
        ".app-container .el-table .el-loading-mask"
    )

    # 权限字符列表
    TABLE_ROLE_KEYS = (
        By.CSS_SELECTOR,
        ".app-container .el-table__body-wrapper "
        "tbody tr.el-table__row td:nth-child(4) .cell"
    )

    # 状态下拉选项
    ROLE_STATUS_OPTIONS = (
        By.CSS_SELECTOR,
        "li.el-select-dropdown__item"
    )

    # 新增角色按钮
    ADD_ROLE_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'app-container')]"
        "//button[.//span[normalize-space()='新增']]"
    )

    # 新增角色弹窗 XPath
    ADD_ROLE_DIALOG_XPATH = (
        "("
        "//div[contains(concat(' ',normalize-space(@class),' '),"
        "' el-dialog ')]"
        "[.//span[contains(@class,'el-dialog__title') "
        "and normalize-space()='添加角色']]"
        ")[last()]"
    )

    # 新增角色弹窗
    ADD_ROLE_DIALOG = (
        By.XPATH,
        ADD_ROLE_DIALOG_XPATH
    )

    # 角色名称输入框
    ADD_ROLE_NAME_INPUT = (
        By.XPATH,
        ADD_ROLE_DIALOG_XPATH +
        "//input[@placeholder='请输入角色名称']"
    )

    # 权限字符输入框
    ADD_ROLE_KEY_INPUT = (
        By.XPATH,
        ADD_ROLE_DIALOG_XPATH +
        "//input[@placeholder='请输入权限字符']"
    )

    # 角色顺序输入框
    ADD_ROLE_SORT_INPUT = (
        By.XPATH,
        ADD_ROLE_DIALOG_XPATH +
        "//div[contains(@class,'el-form-item')]"
        "[.//label[normalize-space()='角色顺序']]"
        "//input"
    )

    # 角色状态单选框组
    ADD_ROLE_STATUS_GROUP = (
        By.XPATH,
        ADD_ROLE_DIALOG_XPATH +
        "//div[contains(@class,'el-radio-group')]"
    )

    # 角色备注输入框
    ADD_ROLE_REMARK_INPUT = (
        By.XPATH,
        ADD_ROLE_DIALOG_XPATH +
        "//textarea[@placeholder='请输入内容']"
    )

    # 新增角色确定按钮
    ADD_ROLE_SUBMIT_BUTTON = (
        By.XPATH,
        ADD_ROLE_DIALOG_XPATH +
        "//div[contains(@class,'dialog-footer')]"
        "//button[contains(@class,'el-button--primary')]"
    )

    # 新增角色取消按钮
    ADD_ROLE_CANCEL_BUTTON = (
        By.XPATH,
        ADD_ROLE_DIALOG_XPATH +
        "//div[contains(@class,'dialog-footer')]"
        "//button[not(contains(@class,'el-button--primary'))]"
    )

    # 新增角色表单字段定位器映射
    ADD_ROLE_FORM_INPUTS = {
        "role_name": ADD_ROLE_NAME_INPUT,
        "role_key": ADD_ROLE_KEY_INPUT,
        "role_sort": ADD_ROLE_SORT_INPUT,
        "remark": ADD_ROLE_REMARK_INPUT
    }

    # 删除确认弹窗
    DELETE_ROLE_CONFIRM_DIALOG = (
        By.XPATH,
        "(//div[contains(concat(' ',normalize-space(@class),' '),"
        "' el-message-box ')])[last()]"
    )

    # 删除确认按钮
    DELETE_ROLE_CONFIRM_BUTTON = (
        By.XPATH,
        DELETE_ROLE_CONFIRM_DIALOG[1] +
        "//button[contains(@class,'el-button--primary')]"
        "[.//span[normalize-space()='确定']]"
    )

    # 角色状态修改确认弹窗
    ROLE_STATUS_CONFIRM_DIALOG = DELETE_ROLE_CONFIRM_DIALOG

    # 状态修改确认提示内容
    ROLE_STATUS_CONFIRM_MESSAGE = (
        By.XPATH,
        ROLE_STATUS_CONFIRM_DIALOG[1] +
        "//div[contains(@class,'el-message-box__message')]"
    )

    # 状态修改取消按钮
    ROLE_STATUS_CANCEL_BUTTON = (
        By.XPATH,
        ROLE_STATUS_CONFIRM_DIALOG[1] +
        "//div[contains(@class,'el-message-box__btns')]"
        "//button[normalize-space(.)='取消']"
    )

    # 状态修改确定按钮
    ROLE_STATUS_CONFIRM_BUTTON = (
        By.XPATH,
        ROLE_STATUS_CONFIRM_DIALOG[1] +
        "//div[contains(@class,'el-message-box__btns')]"
        "//button[contains(@class,'el-button--primary')]"
        "[normalize-space(.)='确定']"
    )

    # 操作结果消息
    ROLE_RESULT_MESSAGE = (
        By.CSS_SELECTOR,
        ".el-message__content"
    )

    # 添加或修改角色的通用弹窗
    ROLE_FORM_DIALOG_XPATH = (
        "("
        "//div[contains(concat(' ',normalize-space(@class),' '),"
        "' el-dialog ')]"
        "[.//span[contains(@class,'el-dialog__title') "
        "and (normalize-space()='添加角色' "
        "or normalize-space()='修改角色')]]"
        ")[last()]"
    )

    # 修改角色弹窗
    EDIT_ROLE_DIALOG_XPATH = (
        "("
        "//div[contains(concat(' ',normalize-space(@class),' '),"
        "' el-dialog ')]"
        "[.//span[contains(@class,'el-dialog__title') "
        "and normalize-space()='修改角色']]"
        ")[last()]"
    )

    EDIT_ROLE_DIALOG = (
        By.XPATH,
        EDIT_ROLE_DIALOG_XPATH
    )

    # 修改角色弹窗取消按钮
    EDIT_ROLE_CANCEL_BUTTON = (
        By.XPATH,
        EDIT_ROLE_DIALOG_XPATH +
        "//div[contains(@class,'dialog-footer')]"
        "//button[not(contains(@class,'el-button--primary'))]"
    )

    # 修改角色确定按钮
    EDIT_ROLE_SUBMIT_BUTTON = (
        By.XPATH,
        EDIT_ROLE_DIALOG_XPATH +
        "//div[contains(@class,'dialog-footer')]"
        "//button[contains(@class,'el-button--primary')]"
    )

    # 修改角色名称输入框
    EDIT_ROLE_NAME_INPUT = (
        By.XPATH,
        EDIT_ROLE_DIALOG_XPATH +
        "//input[@placeholder='请输入角色名称']"
    )

    # 修改角色权限字符输入框
    EDIT_ROLE_KEY_INPUT = (
        By.XPATH,
        EDIT_ROLE_DIALOG_XPATH +
        "//input[@placeholder='请输入权限字符']"
    )

    # 修改角色顺序输入框
    EDIT_ROLE_SORT_INPUT = (
        By.XPATH,
        EDIT_ROLE_DIALOG_XPATH +
        "//div[contains(@class,'el-form-item')]"
        "[.//label[normalize-space()='角色顺序']]"
        "//input"
    )

    # 修改角色状态单选框组
    EDIT_ROLE_STATUS_GROUP = (
        By.XPATH,
        EDIT_ROLE_DIALOG_XPATH +
        "//div[contains(@class,'el-radio-group')]"
    )

    # 修改角色备注输入框
    EDIT_ROLE_REMARK_INPUT = (
        By.XPATH,
        EDIT_ROLE_DIALOG_XPATH +
        "//textarea[@placeholder='请输入内容']"
    )

    # ==========================
    # 菜单权限树定位器
    # ==========================

    # 新增角色弹窗中的菜单权限树
    ROLE_MENU_TREE = (
        By.XPATH,
        ROLE_FORM_DIALOG_XPATH +
        "//div[contains(concat(' ',normalize-space(@class),' '),"
        "' tree-border ')]"
    )

    MENU_PERMISSION_FORM = (
        By.XPATH,
        ADD_ROLE_DIALOG_XPATH +
        "//div[contains(@class,'el-form-item')]"
        "[.//label[normalize-space()='菜单权限']]"
    )

    # 展开/折叠复选框
    MENU_EXPAND_CHECKBOX = (
        By.XPATH,
        MENU_PERMISSION_FORM[1] +
        "//label[contains(@class,'el-checkbox')]"
        "[.//span[contains(@class,'el-checkbox__label') "
        "and normalize-space()='展开/折叠']]"
    )

    # 全选/全不选复选框
    MENU_SELECT_ALL_CHECKBOX = (
        By.XPATH,
        MENU_PERMISSION_FORM[1] +
        "//label[contains(@class,'el-checkbox')]"
        "[.//span[contains(@class,'el-checkbox__label') "
        "and normalize-space()='全选/全不选']]"
    )

    # 父子联动复选框
    MENU_PARENT_CHILD_CHECKBOX = (
        By.XPATH,
        MENU_PERMISSION_FORM[1] +
        "//label[contains(@class,'el-checkbox')]"
        "[.//span[contains(@class,'el-checkbox__label') "
        "and normalize-space()='父子联动']]"
    )

    # ==========================
    # 二、页面导航方法
    # ==========================

    def open_role_management(self):
        """进入角色管理页面"""

        UIComponents(self).open_menu(
            parent_locator=self.SYSTEM_MENU,
            menu_locator=self.ROLE_MENU,
            ready_locator=self.ROLE_NAME_INPUT
        )

    def is_role_management_page(self):
        """判断是否进入角色管理页面"""

        return self.is_visible(
            self.ROLE_NAME_INPUT
        )

    # ==========================
    # 三、角色查询业务方法
    # ==========================

    def search_by_role_name(self, role_name):
        """根据角色名称查询"""

        self.input_text(
            self.ROLE_NAME_INPUT,
            role_name
        )

        self.click(self.SEARCH_BUTTON)

        # 等待本次查询完成
        self.wait_for_role_list_refresh()

    def reset_search(self):
        """重置角色查询条件"""

        self.click(self.RESET_BUTTON)
        # 等待本次查询完成
        self.wait_for_role_list_refresh()

    def search_by_role_key(self, role_key):
        """根据权限字符查询角色"""

        self.input_text(
            self.ROLE_KEY_INPUT,
            role_key
        )

        self.click(self.SEARCH_BUTTON)
        # 等待本次查询完成
        self.wait_for_role_list_refresh()

    def select_role_status(self, status):
        """选择角色状态"""

        # 1. 点击状态下拉框
        self.click(self.ROLE_STATUS_SELECT)

        # 2. 等待对应的下拉选项出现
        def find_option(driver):

            options = driver.find_elements(
                *self.ROLE_STATUS_OPTIONS
            )

            for option in options:

                if (
                        option.is_displayed()
                        and option.text.strip() == status
                ):
                    return option

            return False

        # 3. 点击对应状态
        option = self.wait.until(find_option)

        option.click()

    def search_by_role_status(self, status):
        """根据角色状态筛选"""

        self.select_role_status(status)

        self.click(self.SEARCH_BUTTON)

    def search_by_create_time_range(
            self,
            start_date,
            end_date
    ):
        """根据创建时间范围查询角色"""

        # 1. 输入开始日期
        start_input = self.input_text(
            self.START_DATE_INPUT,
            start_date
        )

        # 2. 使用Tab触发开始日期的change事件
        start_input.send_keys(Keys.TAB)

        # 3. 输入结束日期
        end_input = self.input_text(
            self.END_DATE_INPUT,
            end_date
        )

        # 4. 使用Tab触发结束日期的change事件
        end_input.send_keys(Keys.TAB)

        # 5. 点击搜索
        self.click(self.SEARCH_BUTTON)

    def open_add_role_dialog(self):
        """打开新增角色弹窗"""

        # 点击新增按钮
        self.click(self.ADD_ROLE_BUTTON)

        # 等待新增角色弹窗显示
        self.wait_visible(self.ADD_ROLE_DIALOG)

    def cancel_add_role(self):
        """取消新增角色"""

        self.click(self.ADD_ROLE_CANCEL_BUTTON)

        # 等待弹窗关闭
        return self.wait_for_add_role_dialog_closed()

    def fill_add_role_form(
            self,
            *,
            role_name,
            role_key,
            role_sort=0,
            status="正常",
            remark=""
    ):
        """填写新增角色表单"""

        # 1. 填写角色名称
        self.input_text(
            self.ADD_ROLE_NAME_INPUT,
            role_name
        )

        # 2. 填写权限字符
        self.input_text(
            self.ADD_ROLE_KEY_INPUT,
            role_key
        )

        # 3. 填写角色顺序
        self.input_text(
            self.ADD_ROLE_SORT_INPUT,
            str(role_sort)
        )

        # 4. 选择角色状态
        self.select_add_role_status(status)

        # 5. 填写备注
        self.input_text(
            self.ADD_ROLE_REMARK_INPUT,
            remark
        )

    def submit_add_role(self):
        """提交新增角色表单"""

        # 等待之前的消息消失
        self.wait.until(
            lambda driver: not self.get_latest_role_message()
        )

        # 点击确定
        self.click(self.ADD_ROLE_SUBMIT_BUTTON)

        # 等待新增结果消息
        return self.wait.until(
            lambda driver: self.get_latest_role_message()
        )

    def click_add_role_submit(self):
        """点击新增角色弹窗的确定按钮"""

        self.click(
            self.ADD_ROLE_SUBMIT_BUTTON
        )

    def add_role(self, role_data):
        """完整新增角色业务流程"""

        # 1. 打开新增角色弹窗
        self.open_add_role_dialog()

        # 2. 填写角色信息
        self.fill_add_role_form(**role_data)

        # 3. 提交角色信息
        return self.submit_add_role()

    def delete_role_by_name(self, role_name):
        """根据角色名称删除角色"""

        # 1. 搜索指定角色
        self.search_by_role_name(role_name)

        # 2. 判断角色是否存在
        if not self.wait_for_role_presence(role_name):
            return None

        # 3. 等待之前的消息消失
        self.wait.until(
            lambda driver: not self.get_latest_role_message()
        )

        # 4. 点击目标角色的删除按钮
        self.click(
            self.get_delete_role_button_locator(role_name)
        )

        # 5. 等待删除确认弹窗
        self.wait_visible(
            self.DELETE_ROLE_CONFIRM_DIALOG
        )

        # 6. 确认删除
        self.click(
            self.DELETE_ROLE_CONFIRM_BUTTON
        )

        # 7. 等待确认弹窗关闭
        self.wait.until(
            lambda driver: not any(
                dialog.is_displayed()
                for dialog in self.find_elements(
                    self.DELETE_ROLE_CONFIRM_DIALOG
                )
            )
        )

        # 8. 等待删除成功消息
        message = self.wait.until(
            lambda driver: self.get_latest_role_message()
        )

        # 9. 等待列表进入无数据状态
        self.wait_for_empty_result()

        return message

    def open_edit_role_dialog(self, role_name):
        """根据角色名称打开修改角色弹窗"""

        # 1. 搜索指定角色
        self.search_by_role_name(role_name)

        # 2. 等待角色出现在列表
        self.wait_for_role_in_table(role_name)

        # 3. 点击目标角色的修改按钮
        self.click(
            self.get_edit_role_button_locator(role_name)
        )

        # 4. 等待修改角色弹窗显示
        self.wait_visible(self.EDIT_ROLE_DIALOG)

        # 5. 等待菜单权限树加载
        self.wait_visible(self.ROLE_MENU_TREE)

        self.wait_for_menu_node("系统管理")

    def cancel_edit_role(self):
        """取消修改角色"""

        self.click(self.EDIT_ROLE_CANCEL_BUTTON)

        return self.wait_invisible(
            self.EDIT_ROLE_DIALOG
        )

    def add_role_with_menu_permissions(
            self,
            role_data,
            menu_names
    ):
        """新增角色并分配指定菜单权限"""

        # 1. 打开新增角色弹窗
        self.open_add_role_dialog()

        # 2. 填写角色基本信息
        self.fill_add_role_form(**role_data)

        # 3. 等待菜单权限树加载
        self.wait_visible(self.ROLE_MENU_TREE)

        # 4. 选择指定菜单节点
        for menu_name in menu_names:

            self.wait_for_menu_node(menu_name)

            if not self.is_menu_node_checked(menu_name):
                self.select_menu_node(menu_name)

            # 等待节点选中
            self.wait.until(
                lambda driver: self.is_menu_node_checked(
                    menu_name
                )
            )

        # 5. 提交新增角色
        return self.submit_add_role()

    def set_menu_node_checked(self, menu_name, checked):
        """设置指定菜单节点的选中状态"""

        # 1. 获取当前状态
        current_state = self.is_menu_node_checked(
            menu_name
        )

        # 2. 只有状态不一致时才点击
        if current_state != checked:
            self.select_menu_node(menu_name)

            # 3. 等待状态发生变化
            self.wait.until(
                lambda driver:
                self.is_menu_node_checked(menu_name) == checked
            )

        return self.is_menu_node_checked(menu_name)

    def get_menu_node_state(self, menu_name):
        """获取菜单节点的完整选中状态"""

        element = self.wait_visible(
            self.get_menu_node_checkbox_state_locator(
                menu_name
            )
        )

        classes = element.get_attribute("class").split()

        return {
            "checked": "is-checked" in classes,
            "indeterminate": "is-indeterminate" in classes
        }

    def submit_edit_role(self):
        """提交修改角色表单"""

        # 1. 等待之前的消息消失
        self.wait.until(
            lambda driver:
            not self.get_latest_role_message()
        )

        # 2. 点击确定按钮
        self.click(
            self.EDIT_ROLE_SUBMIT_BUTTON
        )

        # 3. 等待修改结果消息
        return self.wait.until(
            lambda driver:
            self.get_latest_role_message()
        )

    def select_edit_role_status(self, status):
        """选择修改角色的状态"""

        locator = self.get_edit_role_status_locator(
            status
        )

        self.click(locator)

    def fill_edit_role_form(
            self,
            *,
            role_key,
            role_sort,
            status,
            remark
    ):
        """填写修改角色的基本信息"""

        # 1. 修改权限字符
        self.input_text(
            self.EDIT_ROLE_KEY_INPUT,
            role_key
        )

        # 2. 修改角色顺序
        self.input_text(
            self.EDIT_ROLE_SORT_INPUT,
            str(role_sort)
        )

        # 3. 修改角色状态
        self.select_edit_role_status(status)

        # 4. 修改备注
        self.input_text(
            self.EDIT_ROLE_REMARK_INPUT,
            remark
        )

    def edit_role_basic_info(
            self,
            role_name,
            update_data
    ):
        """修改角色基本信息"""

        # 1. 打开指定角色的修改窗口
        self.open_edit_role_dialog(role_name)

        # 2. 填写修改后的角色信息
        self.fill_edit_role_form(
            **update_data
        )

        # 3. 提交修改
        return self.submit_edit_role()

    def wait_for_role_list_refresh(self):
        """等待角色列表查询完成"""

        # 先等待加载遮罩出现
        # 使用较短轮询间隔，尽量捕获快速出现的遮罩
        short_wait = WebDriverWait(
            self.driver,
            timeout=1,
            poll_frequency=0.05
        )

        try:

            short_wait.until(
                EC.visibility_of_element_located(
                    self.ROLE_TABLE_LOADING_MASK
                )
            )

        except TimeoutException:

            # 查询可能很快完成，Selenium没有捕获到加载遮罩
            # 经过1秒后再继续读取列表

            return True

        # 捕获到加载遮罩后，继续等待它消失
        return self.wait.until(
            EC.invisibility_of_element_located(
                self.ROLE_TABLE_LOADING_MASK
            )
        )

    # ==========================
    # 四、角色列表获取与等待
    # ==========================

    def get_role_names(self):
        """获取当前列表中的角色名称，自动处理元素失效"""

        def read_names(driver):

            try:
                # 每次重新获取当前页面的元素
                elements = driver.find_elements(
                    *self.TABLE_ROLE_NAMES
                )

                names = []

                for element in elements:

                    # 每个元素只读取一次text
                    name = element.text.strip()

                    if name:
                        names.append(name)

                # 使用字典包装，允许正常返回空列表
                return {
                    "names": names
                }

            except StaleElementReferenceException:

                # DOM发生变化，交给WebDriverWait重新尝试
                return False

        result = self.wait.until(read_names)

        return result["names"]

    def wait_for_role_names(self, keyword=None):
        """等待角色列表加载或查询结果更新"""

        def get_names(driver):

            try:
                names = []

                elements = driver.find_elements(
                    *self.TABLE_ROLE_NAMES
                )

                for element in elements:

                    name = element.text.strip()

                    if name:
                        names.append(name)

                # 没有数据时继续等待
                if not names:
                    return False

                # 验证所有结果是否符合查询条件
                if keyword and not all(
                        keyword in name
                        for name in names
                ):
                    return False

                return names

            except StaleElementReferenceException:

                # 表格重绘，重新获取元素
                return False

        return self.wait.until(get_names)

    def wait_for_empty_result(self):
        """等待角色列表无数据"""

        return self.wait_visible(
            self.EMPTY_TEXT
        ).is_displayed()

    def get_role_name_input_value(self):
        """获取角色名称查询框的值"""

        return self.get_value(
            self.ROLE_NAME_INPUT
        )

    def get_role_keys(self):
        """获取当前列表中的权限字符"""

        elements = self.find_elements(
            self.TABLE_ROLE_KEYS
        )

        return [
            element.text.strip()
            for element in elements
            if element.text.strip()
        ]

    def wait_for_role_keys(self, keyword):
        """等待权限字符查询结果出现"""

        def get_keys(driver):

            try:
                # 1. 重新获取当前页面的权限字符元素
                elements = driver.find_elements(
                    *self.TABLE_ROLE_KEYS
                )

                # 2. 获取权限字符文本
                keys = []

                for element in elements:

                    key = element.text.strip()

                    if key:
                        keys.append(key)

                # 3. 验证查询结果是否符合预期
                if keys and all(
                        keyword.casefold() in key.casefold()
                        for key in keys
                ):
                    return keys

                return False

            except StaleElementReferenceException:
                # DOM 发生变化，本次读取失败
                # 返回 False，让 WebDriverWait 重新尝试
                return False

        # 4. 等待成功获取符合条件的查询结果
        return self.wait.until(get_keys)

    def get_role_records(self):
        """获取当前角色列表的完整记录，自动处理元素失效"""

        def read_records(driver):

            try:
                # 每次重新获取最新的表格行
                rows = driver.find_elements(
                    *self.TABLE_ROWS
                )

                records = []

                for row in rows:

                    # 获取当前行的所有单元格
                    cells = row.find_elements(
                        By.CSS_SELECTOR,
                        "td"
                    )

                    if len(cells) < 7:
                        return False

                    # 获取状态开关
                    status_switch = row.find_element(
                        By.CSS_SELECTOR,
                        ".el-switch[role='switch']"
                    )

                    # 获取状态开关的CSS类
                    status_classes = (
                            status_switch.get_attribute("class") or ""
                    ).split()

                    records.append({

                        "role_id": cells[1].text.strip(),

                        "role_name": cells[2].text.strip(),

                        "role_key": cells[3].text.strip(),

                        "role_sort": cells[4].text.strip(),

                        "status": (
                            "true"
                            if "is-checked" in status_classes
                            else "false"
                        ),

                        "create_time": cells[6].text.strip()

                    })

                # 使用字典包装，确保即使列表为空也表示读取成功
                return {"records": records}

            except StaleElementReferenceException:
                # DOM 发生变化，本次读取失败，重新尝试
                return False

        # 等待成功获取一份完整的表格数据
        result = self.wait.until(read_records)

        return result["records"]

    def wait_for_role_names_equal(self, expected_names):
        """等待角色列表与预期名称集合一致"""

        expected_names = set(expected_names)

        def check_result(driver):
            elements = driver.find_elements(
                *self.TABLE_ROLE_NAMES
            )

            actual_names = [
                element.text.strip()
                for element in elements
                if element.text.strip()
            ]

            if (
                    actual_names
                    and set(actual_names) == expected_names
            ):
                return actual_names

            return False

        return self.wait.until(check_result)

    def get_add_role_status_locator(self, status):
        """根据状态文字动态生成单选框定位器"""

        return (
            By.XPATH,
            self.ADD_ROLE_DIALOG_XPATH +
            "//div[contains(@class,'el-radio-group')]"
            "//label[contains(@class,'el-radio')]"
            f"[.//span[contains(@class,'el-radio__label') "
            f"and normalize-space()='{status}']]"
        )

    def select_add_role_status(self, status):
        """选择新增角色的状态"""

        locator = self.get_add_role_status_locator(
            status
        )

        self.click(locator)

    def get_add_role_status(self):
        """获取新增角色当前选中的状态"""

        locator = (
            By.XPATH,
            self.ADD_ROLE_DIALOG_XPATH +
            "//div[contains(@class,'el-radio-group')]"
            "//label[contains(@class,'el-radio') "
            "and contains(@class,'is-checked')]"
            "//span[contains(@class,'el-radio__label')]"
        )

        return self.get_text(locator)

    def get_role_row_locator(self, role_name):
        """根据角色名称定位角色数据行"""

        return (
            By.XPATH,
            "//tr[contains(@class,'el-table__row')]"
            f"[.//td[3][normalize-space(.)='{role_name}']]"
        )

    def get_delete_role_button_locator(self, role_name):
        """根据角色名称定位对应的删除按钮"""

        row_locator = self.get_role_row_locator(
            role_name
        )

        return (
            By.XPATH,
            row_locator[1] +
            "//button[contains(@class,'el-button--text')]"
            "[.//i[contains(@class,'el-icon-delete')]]"
            "[.//span[normalize-space()='删除']]"
        )

    def get_edit_role_button_locator(self, role_name):
        """根据角色名称定位对应的修改按钮"""

        row_locator = self.get_role_row_locator(
            role_name
        )

        return (
            By.XPATH,
            row_locator[1] +
            "//button[contains(@class,'el-button--text')]"
            "[.//i[contains(@class,'el-icon-edit')]]"
            "[.//span[normalize-space()='修改']]"
        )

    def get_latest_role_message(self):
        """获取最新的可见操作消息"""

        return UIComponents(self).get_latest_message(
            self.ROLE_RESULT_MESSAGE
        )

    def get_add_role_form_values(self):
        """获取新增角色表单中的实际填写值"""

        return {
            "role_name": self.get_value(
                self.ADD_ROLE_NAME_INPUT
            ),

            "role_key": self.get_value(
                self.ADD_ROLE_KEY_INPUT
            ),

            "role_sort": self.get_value(
                self.ADD_ROLE_SORT_INPUT
            ),

            "status": self.get_add_role_status(),

            "remark": self.get_value(
                self.ADD_ROLE_REMARK_INPUT
            )
        }

    def wait_for_role_in_table(self, role_name):
        """等待指定角色出现在列表中"""

        row_locator = self.get_role_row_locator(
            role_name
        )

        def check_role(driver):

            try:
                rows = self.find_elements(row_locator)

                for row in rows:

                    if row.is_displayed():
                        return row

                return False

            except StaleElementReferenceException:
                return False

        return self.wait.until(check_role)

    def wait_for_role_presence(self, role_name):
        """判断指定角色是否存在"""

        row_locator = self.get_role_row_locator(
            role_name
        )

        def check_result(driver):

            try:
                # 判断目标角色是否存在
                rows = self.find_elements(row_locator)

                if any(row.is_displayed() for row in rows):
                    return "present"

                # 判断是否出现无数据提示
                empty_elements = driver.find_elements(
                    *self.EMPTY_TEXT
                )

                if any(
                        element.is_displayed()
                        for element in empty_elements
                ):
                    return "absent"

                return False

            except StaleElementReferenceException:
                return False

        result = self.wait.until(check_result)

        return result == "present"

    def wait_for_add_role_dialog_closed(self):
        """等待新增角色弹窗关闭"""

        return self.wait_invisible(
            self.ADD_ROLE_DIALOG
        )

    def get_menu_node_locator(self, menu_name):
        """根据菜单名称动态生成节点定位器"""

        return (
            By.XPATH,
            self.ROLE_MENU_TREE[1] +
            "//div[contains(@class,'el-tree-node__content')]"
            f"[.//span[contains(@class,'el-tree-node__label') "
            f"and normalize-space()='{menu_name}']]"
        )

    def get_menu_node_checkbox_locator(self, menu_name):
        """获取指定菜单节点的复选框定位器"""

        return (
            By.XPATH,
            self.get_menu_node_locator(menu_name)[1] +
            "//span[contains(@class,'el-checkbox__inner')]"
        )

    def get_menu_node_checkbox_state_locator(self, menu_name):
        """获取指定菜单节点的复选框状态定位器"""

        return (
            By.XPATH,
            self.get_menu_node_locator(menu_name)[1] +
            "//span[contains(@class,'el-checkbox__input')]"
        )

    def wait_for_menu_node(self, menu_name):
        """等待指定菜单节点加载完成"""

        return self.wait_visible(
            self.get_menu_node_locator(menu_name)
        )

    def select_menu_node(self, menu_name):
        """选择指定菜单节点"""

        self.click(
            self.get_menu_node_checkbox_locator(menu_name)
        )

    def is_menu_node_checked(self, menu_name):
        """判断指定菜单节点是否被选中"""

        element = self.wait_visible(
            self.get_menu_node_checkbox_state_locator(
                menu_name
            )
        )

        classes = element.get_attribute("class").split()

        return "is-checked" in classes

    def get_menu_node_states(self):
        """获取整棵菜单权限树的节点状态"""

        def read_states(driver):

            try:
                # 1. 获取菜单权限树
                tree = driver.find_element(
                    *self.ROLE_MENU_TREE
                )

                # 2. 获取树中的所有节点内容
                nodes = tree.find_elements(
                    By.CSS_SELECTOR,
                    ".el-tree-node__content"
                )

                states = {}

                # 3. 遍历每一个节点
                for node in nodes:
                    # 获取节点名称
                    label_element = node.find_element(
                        By.CSS_SELECTOR,
                        ".el-tree-node__label"
                    )

                    menu_name = label_element.text.strip()

                    # 获取复选框状态元素
                    checkbox = node.find_element(
                        By.CSS_SELECTOR,
                        ".el-checkbox__input"
                    )

                    # 获取当前复选框的class
                    classes = checkbox.get_attribute(
                        "class"
                    ).split()

                    # 保存节点状态
                    states[menu_name] = {
                        "checked": "is-checked" in classes,
                        "indeterminate": (
                                "is-indeterminate" in classes
                        )
                    }

                return states if states else False

            except StaleElementReferenceException:
                return False

        return self.wait.until(read_states)

    def get_checked_menu_nodes(self):
        """获取所有完全选中的菜单节点"""

        states = self.get_menu_node_states()

        return [
            menu_name
            for menu_name, state in states.items()
            if state["checked"]
        ]

    def get_half_checked_menu_nodes(self):
        """获取所有半选中的菜单节点"""

        states = self.get_menu_node_states()

        return [
            menu_name
            for menu_name, state in states.items()
            if state["indeterminate"]
        ]

    def get_menu_control_state_locator(self, control_locator):
        """获取菜单权限控制项的状态定位器"""

        return (
            By.XPATH,
            control_locator[1] +
            "//span[contains(@class,'el-checkbox__input')]"
        )

    def is_menu_control_checked(self, control_locator):
        """判断菜单权限控制项是否选中"""

        element = self.wait_visible(
            self.get_menu_control_state_locator(
                control_locator
            )
        )

        classes = element.get_attribute("class").split()

        return "is-checked" in classes

    def click_menu_expand(self):
        """点击菜单树展开/折叠"""

        self.click(self.MENU_EXPAND_CHECKBOX)

    def click_menu_select_all(self):
        """点击菜单树全选/全不选"""

        self.click(self.MENU_SELECT_ALL_CHECKBOX)

    def click_menu_parent_child(self):
        """点击菜单树父子联动"""

        self.click(self.MENU_PARENT_CHILD_CHECKBOX)

    def is_menu_node_expanded(self, menu_name):
        """判断菜单节点是否展开"""

        element = self.wait_visible(
            self.get_menu_node_expand_icon_locator(
                menu_name
            )
        )

        classes = element.get_attribute("class").split()

        return "expanded" in classes

    def is_menu_node_indeterminate(self, menu_name):
        """判断菜单节点是否处于半选中状态"""

        element = self.wait_visible(
            self.get_menu_node_checkbox_state_locator(
                menu_name
            )
        )

        classes = element.get_attribute("class").split()

        return "is-indeterminate" in classes

    def wait_for_menu_node_expanded(self, menu_name, expanded):
        """等待菜单节点达到指定展开状态"""

        locator = self.get_menu_node_expand_icon_locator(
            menu_name
        )

        def check_state(driver):

            try:
                element = driver.find_element(*locator)

                classes = element.get_attribute("class").split()

                return ("expanded" in classes) is expanded

            except StaleElementReferenceException:
                return False

        return self.wait.until(check_state)

    def get_menu_node_expand_icon_locator(self, menu_name):
        """获取指定菜单节点的展开箭头定位器"""

        return (
            By.XPATH,
            self.get_menu_node_locator(menu_name)[1] +
            "//span[contains(@class,'el-tree-node__expand-icon')]"
        )

    def expand_menu_node(self, menu_name):
        """展开指定菜单节点"""

        self.wait_for_menu_node(menu_name)

        if not self.is_menu_node_expanded(menu_name):
            self.click(
                self.get_menu_node_expand_icon_locator(
                    menu_name
                )
            )

        return self.wait.until(
            lambda driver: self.is_menu_node_expanded(
                menu_name
            )
        )

    def get_edit_role_status_locator(self, status):
        """根据状态文字生成修改角色状态定位器"""

        return (
            By.XPATH,
            self.EDIT_ROLE_DIALOG_XPATH +
            "//div[contains(@class,'el-radio-group')]"
            "//label[contains(@class,'el-radio')]"
            f"[.//span[contains(@class,'el-radio__label') "
            f"and normalize-space()='{status}']]"
        )

    def get_edit_role_form_values(self):
        """获取修改角色表单的实际数据"""

        # 获取当前选中的状态
        status_locator = (
            By.XPATH,
            self.EDIT_ROLE_DIALOG_XPATH +
            "//div[contains(@class,'el-radio-group')]"
            "//label[contains(@class,'el-radio') "
            "and contains(@class,'is-checked')]"
            "//span[contains(@class,'el-radio__label')]"
        )

        return {
            "role_name": self.get_value(
                self.EDIT_ROLE_NAME_INPUT
            ),

            "role_key": self.get_value(
                self.EDIT_ROLE_KEY_INPUT
            ),

            "role_sort": self.get_value(
                self.EDIT_ROLE_SORT_INPUT
            ),

            "status": self.get_text(
                status_locator
            ),

            "remark": self.get_value(
                self.EDIT_ROLE_REMARK_INPUT
            )
        }

    def get_role_form_error_locator(self, field):
        """根据表单字段动态生成错误提示定位器"""

        input_locator = self.ADD_ROLE_FORM_INPUTS[field]

        return UIComponents.get_form_error_locator(
            input_locator
        )

    def get_role_form_error(self, field):
        """获取指定角色表单字段的错误提示"""

        error_locator = (
            self.get_role_form_error_locator(field)
        )

        return self.get_text(error_locator)

    def get_role_status_switch_locator(self, role_name):
        """根据角色名称定位对应的状态开关"""

        row_locator = self.get_role_row_locator(
            role_name
        )

        return (
            By.XPATH,
            row_locator[1] +
            "//div[contains(concat(' ',normalize-space(@class),' '),"
            "' el-switch ') and @role='switch']"
        )

    def get_role_switch_status(self, role_name):
        """获取指定角色的开关状态"""

        locator = self.get_role_status_switch_locator(
            role_name
        )

        def read_status(driver):

            try:

                element = driver.find_element(*locator)

                if not element.is_displayed():
                    return False

                # 获取开关的全部CSS类
                classes = (
                        element.get_attribute("class") or ""
                ).split()

                # 根据is-checked判断开关状态
                return (
                    "true"
                    if "is-checked" in classes
                    else "false"
                )

            except StaleElementReferenceException:
                return False

        return self.wait.until(read_status)

    def wait_for_role_switch_status(
            self,
            role_name,
            expected_status
    ):
        """等待指定角色达到预期的开关状态"""

        locator = self.get_role_status_switch_locator(
            role_name
        )

        def check_status(driver):

            try:

                # 每次轮询重新定位开关
                element = driver.find_element(*locator)

                if not element.is_displayed():
                    return False

                # 获取当前CSS类
                classes = (
                        element.get_attribute("class") or ""
                ).split()

                # 获取当前开关状态
                actual_status = (
                    "true"
                    if "is-checked" in classes
                    else "false"
                )

                # 判断状态是否符合预期
                return actual_status == expected_status

            except StaleElementReferenceException:
                return False

        return self.wait.until(
            check_status,
            message=(
                f"角色 {role_name} 的开关状态"
                f"未达到预期：{expected_status}"
            )
        )

    def click_role_status_switch(self, role_name):
        """点击指定角色的状态开关"""

        locator = self.get_role_status_switch_locator(
            role_name
        )

        self.click(locator)

        # 等待状态修改确认弹窗出现
        self.wait_visible(
            self.ROLE_STATUS_CONFIRM_DIALOG
        )

    def get_role_status_confirm_message(self):
        """获取角色状态修改确认提示"""

        return self.get_text(
            self.ROLE_STATUS_CONFIRM_MESSAGE
        )

    def cancel_role_status_change(self):
        """取消角色状态修改"""

        self.click(
            self.ROLE_STATUS_CANCEL_BUTTON
        )

        return self.wait_invisible(
            self.ROLE_STATUS_CONFIRM_DIALOG
        )

    def reload_role_management(self):
        """重新加载角色管理页面并等待列表恢复"""

        self.driver.refresh()

        self.wait_visible(
            self.ROLE_NAME_INPUT
        )

        self.wait_for_role_names()

    def confirm_role_status_change(self):
        """确认角色状态修改，并返回操作结果消息"""

        # 1. 等待之前的消息消失
        self.wait.until(
            lambda driver: not self.get_latest_role_message()
        )

        # 2. 点击确认按钮
        self.click(
            self.ROLE_STATUS_CONFIRM_BUTTON
        )

        # 3. 等待确认弹窗关闭
        self.wait_invisible(
            self.ROLE_STATUS_CONFIRM_DIALOG
        )

        # 4. 等待状态修改结果消息
        return self.wait.until(
            lambda driver: self.get_latest_role_message(),
            message="未获取到角色状态修改结果消息"
        )