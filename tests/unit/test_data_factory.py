
import pytest

from factories.data_factory import (
    make_valid_user_data,
    make_valid_role_data,
    make_valid_post_data,
    make_valid_dept_data,
    make_dept_family_data
)

pytestmark = pytest.mark.unit
@pytest.mark.parametrize(
    "factory, field, prefix",
    [
        (make_valid_user_data, "username", "auto_"),
        (make_valid_role_data, "role_name", "auto_role_"),
        (make_valid_post_data, "post_code", "autopost"),
        (make_valid_dept_data, "dept_name", "auto_dept_")
    ]
)
def test_factory_unique_data(factory, field, prefix):
    """验证测试数据的命名规则及独立性"""

    first = factory()

    second = factory()

    assert first[field].startswith(prefix)

    assert second[field].startswith(prefix)

    assert first[field] != second[field]

    assert first is not second


def test_dept_family_data():
    """验证三级部门数据的父子关系"""

    parent, child, grandchild = make_dept_family_data()

    assert child["parent_dept"] == parent["dept_name"]

    assert grandchild["parent_dept"] == child["dept_name"]

    names = {
        parent["dept_name"],
        child["dept_name"],
        grandchild["dept_name"]
    }

    assert len(names) == 3
