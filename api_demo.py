
import requests

from config.settings import (
    API_BASE_URL,
    USERNAME,
    PASSWORD
)


# 1. 创建 HTTP 会话
session = requests.Session()

# 2. 设置基础请求头
session.headers.update({
    "Content-Type": "application/json"
})


# 3. 定义登录接口地址
login_url = f"{API_BASE_URL}/login"

# 4. 准备登录数据
login_data = {
    "username": USERNAME,
    "password": PASSWORD,
    "code": "",
    "uuid": ""
}


# 5. 发送登录请求
response = session.post(
    login_url,
    json=login_data,
    timeout=10
)

# 6. 验证 HTTP 请求是否成功
response.raise_for_status()

# 7. 解析 JSON 响应
result = response.json()

# 8. 验证业务响应
assert result.get("code") == 200, (
    f"登录失败：{result.get('msg')}"
)

# 9. 提取 Token
token = result.get("token")

assert token, "登录成功，但没有获取到 Token"

# 10. 将 Token 保存到 Session 公共请求头
session.headers.update({
    "Authorization": f"Bearer {token}"
})

print("接口登录成功")
print("Token 获取成功")
print("Session 认证配置成功")


# 11. 定义岗位查询接口
post_list_url = (
    f"{API_BASE_URL}/system/post/list"
)

# 12. 设置查询参数
params = {
    "pageNum": 1,
    "pageSize": 10
}

# 13. 发送查询请求
response = session.get(
    post_list_url,
    params=params,
    timeout=10
)

# 14. 验证 HTTP 状态码
response.raise_for_status()

# 15. 解析响应数据
result = response.json()

# 16. 验证业务状态
assert result.get("code") == 200, (
    f"查询岗位失败：{result.get('msg')}"
)

# 17. 获取岗位列表
post_list = result.get("rows", [])

# 18. 验证响应结构
assert isinstance(post_list, list), (
    "岗位列表的数据类型不正确"
)

print("岗位查询成功")
print("岗位总数：", result.get("total"))
print("当前页数据条数：", len(post_list))

# 19. 输出岗位名称
for post in post_list:
    print(
        "岗位名称：",
        post.get("postName")
    )

# 20. 关闭 Session
session.close()
