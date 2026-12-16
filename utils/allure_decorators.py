
import allure


def allure_case(*, feature, story, title):
    """
    统一封装 Allure 测试用例装饰器

    :param feature: 功能模块
    :param story: 业务场景
    :param title: 测试用例标题
    """

    def decorator(func):

        # 添加测试用例标题
        func = allure.title(title)(func)

        # 添加业务场景
        func = allure.story(story)(func)

        # 添加功能模块
        func = allure.feature(feature)(func)

        return func

    return decorator
