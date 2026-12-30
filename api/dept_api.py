
from api.base_api import BaseApi


class DeptApi(BaseApi):
    """若依部门管理业务接口"""

    DEPT_URL = "/system/dept"

    def __init__(self, session=None):
        super().__init__(session=session)

    def get_dept_list(self, params=None):
        """查询部门列表"""

        return self.get(
            f"{self.DEPT_URL}/list",
            params=params or {}
        )

    def get_dept_exclude_list(self, dept_id):
        """查询排除指定部门及其子孙部门的列表"""

        return self.get(
            f"{self.DEPT_URL}/list/exclude/{dept_id}"
        )

    def get_dept_detail(self, dept_id):
        """查询部门详情"""

        return self.get(
            f"{self.DEPT_URL}/{dept_id}"
        )

    def add_dept(self, dept_data):
        """新增部门"""

        return self.post(
            self.DEPT_URL,
            json=dept_data
        )

    def update_dept(self, dept_data):
        """修改部门"""

        return self.put(
            self.DEPT_URL,
            json=dept_data
        )

    def update_dept_sort(self, dept_ids, order_nums):
        """修改部门排序"""

        return self.put(
            f"{self.DEPT_URL}/updateSort",
            json={
                "deptIds": ",".join(
                    str(item) for item in dept_ids
                ),
                "orderNums": ",".join(
                    str(item) for item in order_nums
                )
            }
        )

    def delete_dept(self, dept_id):
        """删除指定部门"""

        return self.delete(
            f"{self.DEPT_URL}/{dept_id}"
        )
