
from factories.api_user_factory import ApiUserFactory


user_data = ApiUserFactory.build()

print("生成的 API 用户数据：")

for key, value in user_data.items():
    print(f"{key}: {value}")
