
import pytest

from pages.user_page import UserPage
from pages.role_page import RolePage
from pages.post_page import PostPage
from pages.dept_page import DeptPage


@pytest.fixture(scope="function")
def user_page(logged_in_driver):
    """提供已经登录并进入用户管理页面的对象"""

    page = UserPage(logged_in_driver)

    page.open_user_management()

    return page


@pytest.fixture(scope="function")
def role_page(logged_in_driver):
    """提供已经登录并进入角色管理页面的对象"""

    page = RolePage(logged_in_driver)

    page.open_role_management()

    return page


@pytest.fixture(scope="function")
def post_page(logged_in_driver):
    """提供已经登录并进入岗位管理页面的对象"""

    page = PostPage(logged_in_driver)

    page.open_post_management()

    return page


@pytest.fixture(scope="function")
def dept_page(logged_in_driver):
    """提供已经登录并进入部门管理页面的对象"""

    page = DeptPage(logged_in_driver)

    page.open_dept_management()

    return page
