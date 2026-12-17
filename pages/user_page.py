
from components.ui_components import UIComponents
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support import expected_conditions as EC

class UserPage(BasePage):
    """若依用户管理页面对象"""

    # ==========================
    # 一、页面元素定位器
    # ==========================

    # 系统管理菜单
    SYSTEM_MENU = (
        By.XPATH,
        "//div[contains(@class,'el-submenu__title')][.//span[normalize-space()='系统管理']]"
    )

    # 用户管理菜单
    USER_MENU = (
        By.XPATH,
        "//li[@role='menuitem' and contains(@class,'el-menu-item')][.//span[normalize-space()='用户管理']]"
    )

    # 用户名称输入框
    USERNAME_INPUT = (
        By.CSS_SELECTOR,
        'input.el-input__inner[placeholder="请输入用户名称"]'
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

    # 新增按钮
    ADD_BUTTON = (
        By.XPATH,
        "//button[.//span[normalize-space()='新增']]"
    )

    # 用户列表数据行
    TABLE_ROWS = (
        By.CSS_SELECTOR,
        "tr.el-table__row"
    )

    # 用户列表中的用户名
    TABLE_USERNAMES = (
        By.CSS_SELECTOR,
        "tr.el-table__row > td:nth-child(3) a.link-type"
    )

    EMPTY_TEXT = (
        By.CSS_SELECTOR,
        ".el-table__empty-text"
    )

    # 删除确认弹窗
    DELETE_CONFIRM_DIALOG = (
        By.CSS_SELECTOR,
        ".el-message-box"
    )

    # 删除确认按钮
    DELETE_CONFIRM_BUTTON = (
        By.XPATH,
        "//div[contains(@class,'el-message-box')]"
        "//button[contains(@class,'el-button--primary')]"
        "[.//span[normalize-space()='确定']]"
    )

    # 新增用户弹窗
    ADD_DIALOG_XPATH = (
        "//div[contains(concat(' ',normalize-space(@class),' '),"
        "' el-dialog ')]"
        "[.//span[normalize-space()='添加用户']]"
    )

    ADD_DIALOG = (
        By.XPATH,
        ADD_DIALOG_XPATH
    )

    # 弹窗标题
    ADD_DIALOG_TITLE = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//span[contains(@class,'el-dialog__title')]"
    )

    # 用户昵称输入框
    ADD_NICKNAME_INPUT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//input[@placeholder='请输入用户昵称']"
    )

    # 用户名称输入框
    ADD_USERNAME_INPUT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//input[@placeholder='请输入用户名称']"
    )

    # 用户名称错误提示
    ADD_USERNAME_ERROR = (
        By.XPATH,
        ADD_USERNAME_INPUT[1] +
        "/ancestor::div["
        "contains(concat(' ',normalize-space(@class),' '),"
        "' el-form-item ')][1]"
        "//div[contains(@class,'el-form-item__error')]"
    )
    # 用户密码输入框
    ADD_PASSWORD_INPUT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//input[@placeholder='请输入用户密码']"
    )

    # 手机号码输入框
    ADD_PHONE_INPUT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//input[@placeholder='请输入手机号码']"
    )

    # 确定按钮
    ADD_CONFIRM_BUTTON = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//button[.//span[translate(normalize-space(.),' ','')='确定']]"
    )

    # 新增用户提交按钮
    ADD_SUBMIT_BUTTON = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//div[contains(@class,'el-dialog__footer')]"
        "//button[contains(@class,'el-button--primary')]"
        "[.//span[normalize-space()='确 定']]"
    )

    # 取消按钮
    ADD_CANCEL_BUTTON = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//button[.//span[translate(normalize-space(.),' ','')='取消']]"
    )

    # Element UI 消息提示内容
    ADD_RESULT_MESSAGE = (
        By.CSS_SELECTOR,
        ".el-message__content"
    )



    # ==========================
    # 归属部门组件定位器
    # ==========================

    # 归属部门选择框
    ADD_DEPARTMENT_SELECT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//div[contains(concat(' ',normalize-space(@class),' '),"
        "' vue-treeselect__control ')]"
    )

    # 部门搜索输入框
    ADD_DEPARTMENT_INPUT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//input[contains(@class,'vue-treeselect__input')]"
    )

    # 部门下拉菜单
    ADD_DEPARTMENT_MENU = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//div[contains(concat(' ',normalize-space(@class),' '),"
        "' vue-treeselect__menu ')]"
    )

    # 当前选中的部门
    ADD_SELECTED_DEPARTMENT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//div[contains(@class,'vue-treeselect__single-value')]"
    )

    # ==========================
    # 用户性别与状态定位器
    # ==========================

    # 用户性别选择框
    ADD_GENDER_SELECT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//input[@placeholder='请选择性别']"
    )

    # 状态单选框组
    ADD_STATUS_GROUP = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//div[@role='radiogroup']"
    )

    # 当前选中的用户状态
    ADD_SELECTED_STATUS = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//label[@role='radio' and @aria-checked='true']"
        "//span[contains(@class,'el-radio__label')]"
    )

    # ==========================
    # 岗位与角色多选框定位器
    # ==========================

    # 岗位选择框
    ADD_POST_SELECT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//div[contains(@class,'el-form-item')]"
        "[./label[normalize-space()='岗位']]"
        "//div[contains(concat(' ',normalize-space(@class),' '),"
        "' el-select ')]"
    )

    # 角色选择框
    ADD_ROLE_SELECT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//div[contains(@class,'el-form-item')]"
        "[./label[normalize-space()='角色']]"
        "//div[contains(concat(' ',normalize-space(@class),' '),"
        "' el-select ')]"
    )

    # 已选岗位标签
    ADD_SELECTED_POSTS = (
        By.XPATH,
        ADD_POST_SELECT[1] +
        "//span[contains(@class,'el-select__tags-text')]"
    )

    # 已选角色标签
    ADD_SELECTED_ROLES = (
        By.XPATH,
        ADD_ROLE_SELECT[1] +
        "//span[contains(@class,'el-select__tags-text')]"
    )

    # ==========================
    # 邮箱与备注定位器
    # ==========================
    ADD_EMAIL_INPUT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//input[@placeholder='请输入邮箱']"
    )

    ADD_REMARK_INPUT = (
        By.XPATH,
        ADD_DIALOG_XPATH +
        "//textarea[@placeholder='请输入内容']"
    )

    # 新增表单字段定位器映射
    ADD_FORM_INPUTS = {
        "nickname": ADD_NICKNAME_INPUT,
        "username": ADD_USERNAME_INPUT,
        "password": ADD_PASSWORD_INPUT,
        "phone": ADD_PHONE_INPUT,
        "email": ADD_EMAIL_INPUT,
        "remark": ADD_REMARK_INPUT
    }

    # ==========================
    # 二、页面导航方法
    # ==========================

    def open_user_management(self):
        """进入用户管理页面"""

        UIComponents(self).open_menu(
            parent_locator=self.SYSTEM_MENU,
            menu_locator=self.USER_MENU,
            ready_locator=self.USERNAME_INPUT
        )

    def is_user_management_page(self):
        """判断是否进入用户管理页面"""
        return self.is_visible(self.USERNAME_INPUT)

    def is_system_menu_visible(self):
        """判断系统管理菜单是否显示"""
        return self.is_visible(self.SYSTEM_MENU)

    # ==========================
    # 三、页面业务操作方法
    # ==========================

    def search_by_username(self, username):
        """根据用户名查询用户"""

        self.input_text(self.USERNAME_INPUT, username)
        self.click(self.SEARCH_BUTTON)

    def reset_search(self):
        """重置查询条件"""
        self.click(self.RESET_BUTTON)

    def click_add(self):
        """点击新增按钮"""
        self.click(self.ADD_BUTTON)

    def open_add_dialog(self):
        """打开新增用户弹窗"""
        self.click_add()
        self.wait_visible(self.ADD_DIALOG)

    def cancel_add_user(self):
        """点击取消按钮"""
        self.click(self.ADD_CANCEL_BUTTON)

    def fill_add_user_form(
            self,
            nickname="",
            username="",
            password="",
            phone=""
    ):
        """填写新增用户表单"""

        self.input_text(self.ADD_NICKNAME_INPUT, nickname)

        self.input_text(self.ADD_USERNAME_INPUT, username)

        self.input_text(self.ADD_PASSWORD_INPUT, password)

        self.input_text(self.ADD_PHONE_INPUT, phone)

    def fill_complete_user_form(
            self,
            *,
            nickname,
            username,
            password,
            phone,
            department,
            gender,
            status,
            posts,
            roles,
            email="",
            remark=""
    ):
        """填写完整的新增用户表单"""

        # 1. 填写普通文本输入框
        self.fill_add_user_form(
            nickname=nickname,
            username=username,
            password=password,
            phone=phone
        )

        # 2. 填写邮箱
        self.input_email(email)

        # 3. 选择归属部门
        self.select_department(department)

        # 4. 选择用户性别
        self.select_gender(gender)

        # 5. 选择用户状态
        self.select_status(status)

        # 6. 选择岗位
        self.select_posts(posts)

        # 7. 选择角色
        self.select_roles(roles)

        # 8. 填写备注
        self.input_remark(remark)

    def get_department_locator(self, department_name):
        """根据部门名称动态生成定位器"""

        return (
            By.XPATH,
            self.ADD_DEPARTMENT_MENU[1] +
            "//div[contains(concat(' ',normalize-space(@class),' '),"
            "' vue-treeselect__option ')]"
            f"[.//label[normalize-space()='{department_name}']]"
        )

    def select_department(self, department_name):
        """根据部门名称选择归属部门"""

        # 1. 打开部门选择框
        self.click(self.ADD_DEPARTMENT_SELECT)

        # 2. 等待下拉菜单出现
        self.wait_visible(self.ADD_DEPARTMENT_MENU)

        # 3. 输入部门搜索关键词
        self.input_text(
            self.ADD_DEPARTMENT_INPUT,
            department_name
        )

        # 4. 动态生成部门定位器
        locator = self.get_department_locator(
            department_name
        )

        # 5. 点击目标部门
        self.click(locator)

    def get_selected_department(self):
        """获取当前选中的归属部门"""

        return self.get_text(
            self.ADD_SELECTED_DEPARTMENT
        )

    def input_email(self, email):
        """填写用户邮箱"""
        self.input_text(self.ADD_EMAIL_INPUT, email)

    def get_email(self):
        """获取用户邮箱"""
        return self.get_value(self.ADD_EMAIL_INPUT)

    def input_remark(self, remark):
        """填写用户备注"""
        self.input_text(self.ADD_REMARK_INPUT, remark)

    def get_remark(self):
        """获取用户备注"""
        return self.get_value(self.ADD_REMARK_INPUT)

    def submit_add_user(self):
        """提交新增用户表单并等待全局消息"""

        # 等待之前的消息消失，避免读取旧消息
        self.wait.until(
            lambda driver: not self.get_latest_message()
        )

        self.click_add_submit()

        return self.wait.until(
            lambda driver: self.get_latest_message()
        )

    def add_user(self, user_data):
        """完整新增用户业务流程"""

        # 1. 打开新增用户弹窗
        self.open_add_dialog()

        # 2. 填写完整用户信息
        self.fill_complete_user_form(**user_data)

        # 3. 提交新增用户
        return self.submit_add_user()

    def click_add_submit(self):
        """点击新增用户表单的确定按钮"""

        self.click(self.ADD_SUBMIT_BUTTON)

    def get_user_row_locator(self, username):
        """根据用户名动态生成用户数据行定位器"""

        return (
            By.XPATH,
            "//tr[contains(@class,'el-table__row')]"
            f"[.//td[3]//a[normalize-space()='{username}']]"
        )

    def get_user_nickname(self, username):
        """获取指定用户在列表中显示的昵称"""

        row_locator = self.get_user_row_locator(username)

        nickname_locator = (
            By.XPATH,
            row_locator[1] + "/td[4]"
        )

        return self.get_text(nickname_locator)

    def get_delete_button_locator(self, username):
        """根据用户名动态生成删除按钮定位器"""

        row_locator = self.get_user_row_locator(username)

        return (
            By.XPATH,
            row_locator[1] +
            "//button[contains(@class,'el-button--text')]"
            "[contains(@class,'el-button--mini')]"
            "[.//i[contains(@class,'el-icon-delete')]]"
            "[.//span[normalize-space()='删除']]"
        )

    def delete_user_by_username(self, username):
        """根据用户名删除用户"""

        # 1. 搜索指定用户
        self.search_by_username(username)

        # 2. 等待目标用户出现在列表
        self.wait_for_user_in_table(username)

        # 3. 点击目标用户所在行的删除按钮
        self.click(
            self.get_delete_button_locator(username)
        )

        # 4. 等待删除确认弹窗出现
        self.wait_visible(self.DELETE_CONFIRM_DIALOG)

        # 5. 点击确认删除
        self.click(self.DELETE_CONFIRM_BUTTON)

        # 6. 等待确认弹窗关闭
        self.wait.until(
            EC.invisibility_of_element_located(
                self.DELETE_CONFIRM_DIALOG
            )
        )

        # 7. 等待删除成功消息
        message = self.wait.until(
            lambda driver: self.get_latest_message()
        )

        # 8. 等待用户列表显示无数据
        self.wait_for_empty_result()

        return message

    # ==========================
    # 四、页面数据获取方法
    # ==========================

    def get_table_rows(self):
        """获取所有用户数据行"""
        return self.find_elements(self.TABLE_ROWS)

    def get_usernames(self):
        """获取当前页面所有用户名"""
        elements = self.find_elements(self.TABLE_USERNAMES)

        return [
            element.text.strip()
            for element in elements
        ]

    def get_username_input_value(self):
        """获取用户名查询输入框当前的值"""
        return self.get_value(self.USERNAME_INPUT)

    def wait_for_usernames(self):
        """等待用户列表出现数据，并返回用户名列表"""

        def check_usernames(driver):
            try:
                return self.get_usernames()

            except StaleElementReferenceException:
                return False

        return self.wait.until(check_usernames)

    def wait_for_empty_result(self):
        """等待表格显示无数据状态"""

        def check_empty(driver):
            try:
                return (
                        not self.get_usernames()
                        and any(
                    element.is_displayed()
                    for element in self.find_elements(self.EMPTY_TEXT)
                )
                )

            except StaleElementReferenceException:
                return False

        return self.wait.until(check_empty)

    def get_add_dialog_title(self):
        """获取新增用户弹窗标题"""
        return self.get_text(self.ADD_DIALOG_TITLE)

    def wait_for_add_dialog_closed(self):
        """等待新增用户弹窗关闭"""
        return self.wait_invisible(self.ADD_DIALOG)

    def get_add_user_form_values(self):
        """获取新增用户表单中的所有输入值"""

        return {
            "nickname": self.get_value(self.ADD_NICKNAME_INPUT),

            "username": self.get_value(self.ADD_USERNAME_INPUT),

            "password": self.get_value(self.ADD_PASSWORD_INPUT),

            "phone": self.get_value(self.ADD_PHONE_INPUT)
        }

    def get_complete_user_form_values(self):
        """获取完整新增用户表单的数据"""

        return {
            **self.get_add_user_form_values(),

            "email": self.get_email(),

            "department": self.get_selected_department(),

            "gender": self.get_selected_gender(),

            "status": self.get_selected_status(),

            "posts": self.get_selected_posts(),

            "roles": self.get_selected_roles(),

            "remark": self.get_remark()
        }

    def get_gender_option_locator(self, gender):
        """根据性别名称动态生成定位器"""

        return (
            By.XPATH,
            "//div[contains(concat(' ',normalize-space(@class),' '),"
            "' el-select-dropdown ')]"
            "[not(contains(@class,'is-multiple'))]"
            "//li[contains(@class,'el-select-dropdown__item')]"
            "[not(contains(@class,'is-disabled'))]"
            f"[.//span[normalize-space()='{gender}']]"
        )

    def select_gender(self, gender):
        """选择用户性别"""

        # 打开性别下拉框
        self.click(self.ADD_GENDER_SELECT)

        # 动态生成性别选项定位器
        locator = self.get_gender_option_locator(gender)

        # 等待目标选项可见
        option = self.wait.until(
            lambda driver: self._find_visible_option(locator)
        )

        # 点击目标性别
        option.click()

        # 等待选中值更新
        def check_gender(driver):
            try:
                element = self.find_element(self.ADD_GENDER_SELECT)
                return element.get_property("value") == gender

            except StaleElementReferenceException:
                return False

        self.wait.until(check_gender)

    def get_selected_gender(self):
        """获取当前选中的用户性别"""
        return self.get_value(self.ADD_GENDER_SELECT)

    def get_status_locator(self, status):
        """根据状态名称动态生成单选框定位器"""

        return (
            By.XPATH,
            self.ADD_STATUS_GROUP[1] +
            "//label[@role='radio']"
            "[not(@aria-disabled='true')]"
            f"[.//span[normalize-space()='{status}']]"
        )

    def select_status(self, status):
        """选择用户状态"""

        locator = self.get_status_locator(status)

        self.click(locator)

        # 等待目标单选框进入选中状态
        selected_locator = (
            By.XPATH,
            locator[1] + "[@aria-checked='true']"
        )

        self.wait_visible(selected_locator)

    def get_selected_status(self):
        """获取当前选中的用户状态"""
        return self.get_text(self.ADD_SELECTED_STATUS)

    def get_multiple_option_locator(self, option_name):
        """根据选项名称动态生成多选下拉框定位器"""

        return (
            By.XPATH,
            "//div[contains(@class,'el-select-dropdown') "
            "and contains(@class,'is-multiple')]"
            "//li[contains(@class,'el-select-dropdown__item') "
            "and not(contains(@class,'is-disabled'))]"
            f"[.//span[normalize-space()='{option_name}']]"
        )

    def _get_tag_texts(self, locator):
        """获取多选框中所有已选标签"""

        elements = self.find_elements(locator)

        return [
            element.text.strip()
            for element in elements
            if element.text.strip()
        ]

    def _find_visible_option(self, locator):
        """查找当前可见的下拉选项"""

        elements = self.find_elements(locator)

        for element in elements:

            try:
                if element.is_displayed():
                    return element

            except StaleElementReferenceException:
                continue

        return False

    def _has_visible_multiple_dropdown(self):
        """判断多选下拉菜单是否可见"""

        menus = self.find_elements(
            (By.CSS_SELECTOR, ".el-select-dropdown.is-multiple")
        )

        return any(
            menu.is_displayed()
            for menu in menus
        )

    def _select_multiple_options(
            self,
            select_locator,
            selected_locator,
            option_names
    ):
        """通用多选下拉框操作"""

        # 1. 统一处理参数
        if isinstance(option_names, str):
            option_names = [option_names]

        # 2. 获取当前已经选中的选项
        selected_names = self._get_tag_texts(
            selected_locator
        )

        # 3. 过滤掉已经选中的选项
        pending_names = [
            name
            for name in option_names
            if name not in selected_names
        ]

        # 4. 如果全部已经选中，则不重复点击
        if not pending_names:
            return selected_names

        # 5. 打开多选框
        self.click(select_locator)

        try:

            # 6. 逐个选择目标选项
            for name in pending_names:
                locator = self.get_multiple_option_locator(name)

                # 等待目标选项可见
                option = self.wait.until(
                    lambda driver: self._find_visible_option(
                        locator
                    )
                )

                # 点击选项
                option.click()

                # 等待对应 Tag 出现
                self.wait.until(
                    lambda driver: name in self._get_tag_texts(
                        selected_locator
                    )
                )

        finally:

            # 7. 如果下拉菜单仍然打开，则关闭
            if self._has_visible_multiple_dropdown():
                self.click(select_locator)

        # 8. 返回最终选中结果
        return self._get_tag_texts(selected_locator)

    def select_posts(self, post_names):
        """选择一个或多个岗位"""

        return self._select_multiple_options(
            self.ADD_POST_SELECT,
            self.ADD_SELECTED_POSTS,
            post_names
        )

    def get_selected_posts(self):
        """获取所有已选岗位"""

        return self._get_tag_texts(
            self.ADD_SELECTED_POSTS
        )

    def select_roles(self, role_names):
        """选择一个或多个角色"""

        return self._select_multiple_options(
            self.ADD_ROLE_SELECT,
            self.ADD_SELECTED_ROLES,
            role_names
        )

    def get_selected_roles(self):
        """获取所有已选角色"""

        return self._get_tag_texts(
            self.ADD_SELECTED_ROLES
        )

    def get_latest_message(self):
        """获取最新的可见消息提示"""

        return UIComponents(self).get_latest_message(
            self.ADD_RESULT_MESSAGE
        )

    def wait_for_user_in_table(self, username):
        """等待指定用户名出现在用户列表中"""

        def check_user(driver):

            try:
                usernames = self.get_usernames()

                if username in usernames:
                    return usernames

                return False

            except StaleElementReferenceException:
                return False

        return self.wait.until(check_user)

    def get_form_error_locator(self, input_locator):
        """根据输入框定位器生成错误提示定位器"""

        return UIComponents.get_form_error_locator(
            input_locator
        )


    def get_form_error(self, field):
        """获取指定表单字段的错误提示"""

        input_locator = self.ADD_FORM_INPUTS[field]

        error_locator = self.get_form_error_locator(
            input_locator
        )

        return self.get_text(error_locator)

    def is_add_dialog_visible(self):
        """判断新增用户弹窗是否仍然显示"""

        return self.is_visible(self.ADD_DIALOG)

    def wait_for_user_presence(self, username):
        """等待用户查询结果，并判断指定用户是否存在"""

        row_locator = self.get_user_row_locator(username)

        def check_result(driver):

            try:
                # 判断目标用户是否存在
                rows = self.find_elements(row_locator)

                if any(row.is_displayed() for row in rows):
                    return "present"

                # 判断是否已经进入无数据状态
                empty_elements = self.find_elements(
                    self.EMPTY_TEXT
                )

                if any(
                        element.is_displayed()
                        for element in empty_elements
                ):
                    return "absent"

                # 页面可能还在加载，继续等待
                return False

            except StaleElementReferenceException:
                return False

        result = self.wait.until(check_result)

        return result == "present"