# 若依 RuoYi-Vue2 Web 与接口自动化测试实战

本项目用 pytest 组织测试，用 Selenium 操作若依后台，用 Requests 调用后端接口，用 Allure 记录步骤和结果。页面测试覆盖登录、用户、角色、岗位和部门管理。用户管理还支持通过 API 创建用户或修改昵称，再用浏览器核对列表中的数据。

**当前进度（2026-12-17）**　第 7 阶段已实现接口登录、会话复用、测试用户自动清理和 API + UI 联合验证。pytest 默认收集 **119 条**用例。排除 1 条故意失败的 Allure 演示后，日常回归共 **118 条**。

| 测试类型 | 条数 | 运行条件 |
| --- | ---: | --- |
| 框架单元测试 | 13 | Python 测试环境 |
| 纯接口测试 | 4 | 若依后端及其依赖服务 |
| Web UI 测试 | 99 | 若依前后端、Chrome |
| API + UI 混合测试 | 2 | 若依前后端、Chrome，接口与页面连接同一套数据 |

## 1. 安装与快速验证

在项目根目录准备 Python 3.10+ 虚拟环境。已有虚拟环境时，直接激活即可。

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

安装 [项目依赖](requirements.txt) 后，先检查用例收集，再运行单元测试。这两步都可以在若依服务和 Chrome 启动前完成。

```bash
python -m pip install -r requirements.txt
python -m pytest -o addopts= --collect-only -q
python -m pytest -o addopts= -q tests/unit
```

## 2. 准备本地若依环境

1. **启动后端。** 使用 [RuoYi-Vue](https://github.com/yangzongzhuan/RuoYi-Vue) 的 `springboot2` 分支。准备 MySQL、Redis、JDK 和 Maven，创建 `ry-vue` 数据库，导入后端 `sql/` 下的业务 SQL 和 `quartz.sql`。在 `ruoyi-admin/src/main/resources/` 下的 `application-druid.yml` 和 `application.yml` 中分别配置 MySQL 和 Redis，启动 `com.ruoyi.RuoYiApplication`。默认 API 地址为 `http://localhost:8080`。
2. **启动前端。** 准备 Node.js，在 [RuoYi-Vue2](https://github.com/yangzongzhuan/RuoYi-Vue2) 目录执行 `npm install` 和 `npm run dev`。检查 `vue.config.js` 的前端端口和后端代理地址。部署细节见 [若依官方文档](https://doc.ruoyi.vip/ruoyi-vue/document/hjbs.html)。
3. **确认登录条件。** 安装 Google Chrome。首次运行 Selenium 时可能需要联网获取驱动。在自己的本地测试环境手工登录，进入 **系统管理 → 参数设置**，将 `sys.account.captchaEnabled` 设为 `false`，刷新登录页确认验证码已隐藏。
4. **检查基础数据。** 当前用例会查询 `admin` 用户、普通角色（权限字符 `common`）、测试角色、研发部门、项目经理和普通员工岗位。部门用例要求“研发部门”名称唯一，岗位查询要求初始列表中能找到“项目经理”。增删改用例会写入临时数据，请使用独立测试环境。

接口登录会提交空的验证码和 UUID，纯接口测试也依赖本地关闭验证码。完成这项配置后，运行纯接口测试只需保持后端及其依赖服务可用。

[环境配置](config/settings.py) 和 [接口测试 fixture](tests/api/conftest.py) 从当前进程读取以下变量。请在运行 pytest 的终端中设置需要覆盖的值。

| 环境变量 | 用途 | 默认值或可选值 |
| --- | --- | --- |
| `RUOYI_BASE_URL` | 浏览器访问的前端地址 | `http://localhost:8081` |
| `RUOYI_API_BASE_URL` | Requests 直接访问的后端地址 | `http://localhost:8080` |
| `RUOYI_USERNAME` | 登录账号，需要有相应模块的操作权限 | `admin` |
| `RUOYI_PASSWORD` | 登录密码 | 默认使用本地初始化密码 |
| `RUOYI_LOG_LEVEL` | 文件日志级别 | 默认 `INFO`，支持 `DEBUG`、`INFO`、`WARNING`、`ERROR` |
| `KEEP_API_TEST_DATA` | 是否保留 `api_user_data` 创建的用户 | 默认清理，设为 `1` 时保留 |

### 接口测试数据

[ApiUserFactory](factories/api_user_factory.py) 生成以 `api_` 开头的唯一用户名，默认使用部门 ID `103`、岗位 ID `2` 和角色 ID `2`。可在项目根目录运行 `python api_relation_demo.py` 查询本地对应关系。若本地 ID 不同，需同步调整工厂默认值和 [新增用户用例](tests/api/test_api_user_create.py) 中的预期值。

`api_user_data` 通过接口创建用户，按用户名精确查询获得 `userId`，再把数据交给用例。默认在测试结束后按 ID 删除该用户，并重新查询确认清理结果。设置 `KEEP_API_TEST_DATA=1` 后，可用 pytest 的 `-s` 参数查看保留的用户名和 ID。

## 3. 运行测试

以下命令均在激活虚拟环境后的项目根目录执行。[tests/api/](tests/api/) 同时包含纯接口和混合用例。只启动后端时，使用第一条命令。

### 接口与混合测试

```bash
# 纯接口测试，4 条
python -m pytest -o addopts= -v tests/api -k "not api_ui"

# API 创建或修改用户，再通过浏览器验证，2 条
python -m pytest -o addopts= -v tests/api -k api_ui

# 第 7 阶段全部 6 条，生成独立的 Allure 结果
python -m pytest tests/api --alluredir=reports/allure-api-run
```

### 页面测试与完整回归

```bash
# 登录冒烟
python -m pytest -o addopts= -v tests/test_login.py::test_login_success

# 单模块回归，以部门管理为例
python -m pytest -o addopts= -v tests/test_dept.py

# 五个业务模块，共 99 条 UI 用例
python -m pytest -o addopts= -v tests/test_login.py tests/test_user.py tests/test_role.py tests/test_post.py tests/test_dept.py

# 日常完整回归，118 条，排除故意失败的演示
python -m pytest -v --ignore=tests/test_allure_demo.py --alluredir=reports/allure-regression
```

[pytest.ini](pytest.ini) 默认启用 `--clean-alluredir`，每次运行前会清空本次指定的 Allure 结果目录，默认目录为 `reports/allure-results/`。上面的完整回归会重建 `reports/allure-regression/`。需要保留多轮结果时，每轮指定不同目录。带 `-o addopts=` 的命令会关闭配置中的默认参数，适合快速验证。

[截图演示](tests/test_allure_demo.py) 会打开登录页并执行 `assert False`。直接运行 `python -m pytest` 会包含这条用例。`demo` 标记已在配置中注册，演示用例仍缺少对应装饰器，因此完整回归命令按文件排除它。

## 4. 覆盖范围与回归记录

以下条数按 pytest 参数化展开后的用例统计。[pytest.ini](pytest.ini) 将默认收集目录设为 `tests/`，根目录下的 `*_demo.py` 练习脚本单独运行。

| 测试文件 | 条数 | 主要场景 |
| --- | ---: | --- |
| [登录](tests/test_login.py) | 5 | TC001–TC005，正常登录、错误密码、账号和密码必填、退出后清除登录状态及访问后台时跳转 |
| [用户管理](tests/test_user.py) | 22 | 用户名查询、模糊查询、空结果和重置，部门与岗位选择、角色多选、新增、字段校验、重复用户名和删除 |
| [角色管理](tests/test_role.py) | 26 | 多条件筛选、新增、必填与重复校验、独立删除、基本信息编辑、列表状态开关、菜单树联动、权限保存与取消 |
| [岗位管理](tests/test_post.py) | 15 | 编码和名称查询、状态筛选、重置、新增、必填与重复校验、编辑保存与取消、单条与批量删除 |
| [部门管理](tests/test_dept.py) | 31 | 树形层级与展开折叠、查询筛选、增删改、同级重名限制、变更上级、整棵子树迁移、状态联动和父部门删除限制 |
| [接口登录](tests/api/test_api_login.py) | 1 | 验证登录返回的 Token 和 Session 中的 Bearer 认证头 |
| 用户接口 · [列表](tests/api/test_api_user.py)、[新增](tests/api/test_api_user_create.py)、[修改](tests/api/test_api_user_update.py) | 3 | 分页响应结构、创建用户并获取 ID、修改昵称后查询详情核对结果 |
| API + UI · [新增后查询](tests/api/test_api_ui_user.py)、[修改后核对昵称](tests/api/test_api_ui_user_update.py) | 2 | 接口创建用户后从页面查找用户名，接口修改昵称后对照用户详情与列表显示值 |
| [BasePage 单元测试](tests/unit/test_base_page.py) | 8 | 超时信息、空列表、可见性、非法定位器、点击重试、文本输入 |
| [数据工厂单元测试](tests/unit/test_data_factory.py) | 5 | 四类数据的命名与独立性、三级部门父子关系 |
| [Allure 演示](tests/test_allure_demo.py) | 1 | 验证失败截图与附件 |

**第 7 阶段回归记录（2026-12-17）**　本地 `reports/allure-stage7/` 记录了 4 条纯接口测试和 2 条混合测试，6 条均通过。此记录的范围是 `tests/api/`。

## 5. 查看报告与定位失败

安装 Allure 命令行工具后，按第 3 节实际运行的测试选择结果目录。

```bash
allure serve reports/allure-api-run
allure serve reports/allure-regression
```

- **先看失败阶段。** [pytest 钩子](conftest.py) 将每条用例的 `setup`、`call`、`teardown` 结果和耗时写入 `logs/automation.log`。分别检查前置准备、用例操作与断言、测试数据清理。
- **再看现场。** 失败时会记录异常文本。若 `setup` 或 `call` 阶段已有浏览器，钩子还会尝试保存截图到 `reports/screenshots/`，并向 Allure 附加截图、页面标题和去除查询参数及片段的 URL。`teardown` 失败时查阅异常文本和清理日志。
- **遇到等待超时。** 通过 `BasePage.wait_until()` 执行的等待会提供页面对象、等待条件、超时时间以及可用的定位器信息，可据此对照对应页面方法和失败截图。

## 6. 代码导航与续学任务

| 路径 | 职责 |
| --- | --- |
| [根目录 conftest.py](conftest.py) | 管理 Chrome 会话、登录前置条件、各阶段日志和失败附件 |
| [tests/conftest.py](tests/conftest.py) | 基于 `logged_in_driver` 提供 `user_page`、`role_page`、`post_page`、`dept_page` |
| [api/base_api.py](api/base_api.py) | 统一拼接请求地址，复用 Requests Session，记录请求和响应状态，默认超时 10 秒 |
| [api/login_api.py](api/login_api.py) 和 [api/user_api.py](api/user_api.py) | 登录后将 Token 写入 Session，复用认证信息调用用户列表、详情、新增、修改和删除接口 |
| [tests/api/conftest.py](tests/api/conftest.py) | 通过 `login_api`、`user_api` 和 `api_user_data` 管理认证会话与临时用户的生命周期 |
| [pages/](pages/) | [BasePage](pages/base_page.py) 封装定位、显式等待、点击重试和输入，业务页面对象组织页面操作 |
| [components/ui_components.py](components/ui_components.py) | 复用菜单导航、消息提示、单选下拉框、表格等待和字段错误定位 |
| [factories/data_factory.py](factories/data_factory.py) | 生成唯一的用户、角色、岗位、部门及三级部门数据，各模块的 fixture 负责清理 |
| [data/login_data.yaml](data/login_data.yaml) 和 [utils/](utils/) | 存放异常登录数据，提供 YAML 读取、滚动日志和 Allure 用例装饰器 |

### 后续学习任务 · 接入持续集成

先运行单元测试，后端就绪后运行纯接口测试。前端和 Chrome 就绪后执行登录冒烟、其余页面测试和 API + UI 混合测试。为各批次指定独立的 Allure 结果目录，归档测试结果、运行日志和失败截图。
