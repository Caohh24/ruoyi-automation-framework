
from api.base_api import BaseApi


def test_base_api_get():

    # 1. 创建 API 对象
    api = BaseApi()

    # 2. 发送岗位列表查询请求
    response = api.get(
        "/system/post/list",
        params={
            "pageNum": 1,
            "pageSize": 10
        }
    )

    # 3. 验证 HTTP 状态码
    assert response.status_code == 200

    # 4. 解析响应
    result = response.json()

    # 5. 验证业务结果
    assert result.get("code") == 200

    # 6. 验证岗位列表
    assert isinstance(result.get("rows"), list)

    # 7. 关闭 Session
    api.session.close()
