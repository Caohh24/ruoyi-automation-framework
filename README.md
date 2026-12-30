# RuoYi-Vue2 自动化测试框架

基于 **Python、pytest、Selenium 和 Requests** 的若依后台自动化测试项目。它从浏览器验证用户操作，从 HTTP 接口核对业务数据，并通过 Jenkins 在 Windows 上执行回归、发布 Allure 报告。

**111 条纯 API 用例**覆盖登录认证与权限、用户、岗位、角色和部门。只启动若依后端及其依赖，就可以验证[已分配岗位的删除保护](tests/api/test_api_post_delete.py)、[角色数据权限配置](tests/api/test_api_role_data_scope.py)和[部门子树迁移](tests/api/test_api_dept.py)等业务规则。前端就绪后，还可以[通过 API 修改用户昵称，再用 Chrome 核对页面显示](tests/api/test_api_ui_user_update.py)。

[快速开始](#快速开始) · [覆盖范围](#覆盖范围) · [技术栈](#技术栈) · [环境配置](#环境配置) · [运行命令](#运行命令) · [框架与执行链路](#框架与执行链路) · [Jenkins 持续集成](#jenkins-持续集成) · [报告与排障](#报告与排障)

## 快速开始

在包含 [pytest.ini](pytest.ini) 的项目根目录运行。下面的步骤只需要 Python 环境，可以先验证依赖、用例收集和框架单元测试，再启动若依。

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python -m pytest -o addopts= --collect-only -q
python -m pytest -o addopts= -q -m unit
```

**macOS / Linux** 可用 `python3 -m venv .venv` 创建环境，执行 `source .venv/bin/activate` 后复用上面的 `python -m ...` 命令。本文的浏览器和 Jenkins 操作以 Windows 为准。

当前版本默认收集 **226 条**用例，其中 **13 条**单元测试可独立执行。启动若依后端并完成[环境配置](#环境配置)后，先运行登录、退出两条冒烟用例。完整接口回归会增删改数据，请先确认 `RUOYI_API_BASE_URL` 指向独立测试环境。

```powershell
python -m pytest -o addopts= -v -m smoke
python -m pytest -o addopts= -v tests/api -k "not api_ui"
```

前端和 Chrome 就绪后，再运行页面登录和混合场景。

```powershell
python -m pytest -o addopts= -v tests/test_login.py::test_login_success
python -m pytest -o addopts= -v tests/api/test_api_ui_user_update.py
```

## 覆盖范围

按 pytest 展开参数后的测试项计数，每条用例按所在文件归类一次。**日常回归共 225 条**，包括 111 条纯 API、99 条页面、2 条 API + UI 混合和 13 条单元测试。默认收集还包括 1 条主动失败的 Allure 演示。下表统计收集数量，实际通过情况以当次运行结果为准。

### 纯 API 测试

四个管理模块共 **101 条**，另有 **10 条**认证与权限测试。文件链接后的数字为该文件的用例数。

| 模块 | 条数 | 测试文件与条数 | 主要验证内容 |
| --- | ---: | --- | --- |
| 登录认证与权限 | 10 | [登录](tests/api/test_api_login.py) 5、[退出](tests/api/test_api_logout.py) 1、[Token 异常](tests/api/test_api_token.py) 3、[访问权限](tests/api/test_api_permission.py) 1 | 正常与异常登录、退出后旧 Token 失效、缺失或无效的 Token、无角色用户访问受限接口 |
| 用户管理 | 28 | [查询](tests/api/test_api_user.py) 6、[新增](tests/api/test_api_user_create.py) 11、[详情](tests/api/test_api_user_detail.py) 2、[修改](tests/api/test_api_user_update.py) 5、[删除](tests/api/test_api_user_delete.py) 4 | 模糊与组合查询、分页、必填与长度限制、账号和联系方式唯一性、部门、岗位与角色关联、重复及批量删除 |
| 岗位管理 | 23 | [查询与新增](tests/api/test_api_post.py) 11、[修改](tests/api/test_api_post_update.py) 5、[删除](tests/api/test_api_post_delete.py) 5、[业务流程](tests/api/test_api_post_workflow.py) 2 | 名称和编码唯一性、状态切换、已分配岗位删除保护、批量删除、选择列表和完整增删改查 |
| 角色管理 | 34 | [基础检查](tests/api/test_api_role_setup.py) 1、[新增](tests/api/test_api_role_create.py) 7、[查询](tests/api/test_api_role_query.py) 6、[修改](tests/api/test_api_role_update.py) 5、[菜单](tests/api/test_api_role_menu.py) 3、[数据权限](tests/api/test_api_role_data_scope.py) 6、[用户授权](tests/api/test_api_role_user.py) 6 | 角色名称与权限字符唯一性、状态和日期筛选、菜单分配与清空、五种数据权限配置及部门关联、单个和批量授权与取消 |
| 部门管理 | 16 | [部门用例](tests/api/test_api_dept.py) 16 | 同级重名限制、子树排除与迁移、祖先路径更新、启停联动、下级部门和关联用户删除保护、批量排序 |

### 页面、混合与框架测试

| 模块 | 条数 | 验证内容 |
| --- | ---: | --- |
| [登录与退出](tests/test_login.py) | 5 | 正常登录、错误密码、账号与密码必填、退出后清除登录状态、再次访问后台跳转登录页 |
| [用户管理](tests/test_user.py) | 22 | 按用户名查询、模糊查询、空结果、重置、部门树、岗位和角色多选、表单校验、新增、重复用户名和删除 |
| [角色管理](tests/test_role.py) | 26 | 名称、权限字符、状态及日期筛选，菜单树全选、半选与父子联动，权限保存与取消，基本信息修改、状态切换及删除 |
| [岗位管理](tests/test_post.py) | 15 | 编码与名称查询、状态筛选、必填与唯一性、编辑持久化、取消编辑、单条与批量删除 |
| [部门管理](tests/test_dept.py) | 31 | 树形层级、展开折叠、同级重名限制、父子关系、子树迁移、停用限制、向上启用联动及删除保护 |
| [创建后查页面](tests/api/test_api_ui_user.py) 与 [修改后查页面](tests/api/test_api_ui_user_update.py) | 2 | 在用户列表验证接口创建的用户名和修改后的昵称 |
| [BasePage](tests/unit/test_base_page.py) 与 [数据工厂](tests/unit/test_data_factory.py) | 13 | 8 条页面基类测试覆盖等待、异常与输入，5 条数据工厂测试检查唯一性和三级部门关系 |
| [Allure 失败演示](tests/test_allure_demo.py) | 1 | 打开登录页后主动触发断言失败，验证截图、错误信息和页面信息 |

## 技术栈

下表记录本地验证环境。安装依赖时以 [requirements.txt](requirements.txt) 中的版本范围为准。

| 层次 | 工具与版本 | 项目中的用途 |
| --- | --- | --- |
| 运行环境 | Windows 10/11、Python 3.14.6 | 虚拟环境、测试运行和 Windows 批处理 |
| 测试组织 | pytest 9.2.0、PyYAML 6.0.4 | 用例收集、参数化、标记、fixture 生命周期、登录异常数据 |
| 浏览器 | Selenium 4.53.0、Chrome | 页面对象、显式等待、Element UI 组件交互、无头模式和截图 |
| HTTP 客户端 | Requests 2.34.2 | Session 认证、四个管理模块的接口调用、数据准备和清理 |
| 并行执行 | pytest-xdist 3.9.0 | 用 `-n` 将测试分配给多个 worker 进程 |
| 结果采集 | allure-pytest 2.16.2、Python logging | 业务步骤、断言附件、分阶段耗时与滚动日志 |
| 报告发布 | 本地 Allure CLI 2.46.2、Jenkins Allure 插件 3.1.0 | 本地查看报告，Jenkins 使用独立配置的 Allure 命令行工具生成并归档报告 |
| 持续集成 | Git、Jenkins Freestyle | 检出本地 `main` 提交、复用构建环境、执行测试并记录构建结果 |

## 环境配置

### 启动被测系统

此仓库包含测试框架。若依后端、前端、MySQL 和 Redis 需要单独部署。当前本地环境使用 [RuoYi-Vue 的 springboot2 分支](https://github.com/yangzongzhuan/RuoYi-Vue/tree/springboot2) 和 [RuoYi-Vue2 前端](https://github.com/yangzongzhuan/RuoYi-Vue2)。部署步骤见 [若依环境部署说明](https://doc.ruoyi.vip/ruoyi-vue/document/hjbs.html)。

1. **准备数据库与缓存**。启动 MySQL、Redis，创建 `ry-vue` 数据库。导入与后端版本匹配的 `sql/ry_*.sql` 和 `sql/quartz.sql`。
2. **启动后端**。准备 JDK 和 Maven，在 `ruoyi-admin/src/main/resources/` 中配置 `application-druid.yml` 的数据库连接和 `application.yml` 的 Redis 连接。启动 `com.ruoyi.RuoYiApplication`，确认后端可通过 `http://localhost:8080` 访问。
3. **启动前端**。安装 Node.js，在前端目录依次运行 `npm install`、`npm run dev`。检查 `vue.config.js` 中的端口和代理，默认浏览器访问 `http://localhost:8081`。混合测试要求前端代理和接口客户端访问同一套后端数据。
4. **配置登录与权限**。在自己的测试环境手工登录，进入 **系统管理 → 参数设置**，将 `sys.account.captchaEnabled` 设为 `false`，刷新确认验证码已隐藏。接口登录提交空验证码，UI 登录会检查验证码是否可见。测试账号需具备相应模块的查询和写入权限。
5. **准备浏览器**。安装 Chrome，确保运行测试的 Windows 账号能启动浏览器并取得匹配的驱动。纯接口用例在登录配置完成后只需后端及其依赖服务。

### 环境变量

配置由 [settings.py](config/settings.py)、[浏览器 fixture](conftest.py) 和 [API fixture](tests/api/conftest.py) 读取。启动 pytest 前在当前终端或 Jenkins 执行环境设置。

| 变量 | 默认行为 | 说明 |
| --- | --- | --- |
| `RUOYI_BASE_URL` | `http://localhost:8081` | Chrome 访问的前端地址 |
| `RUOYI_API_BASE_URL` | `http://localhost:8080` | Requests 直连的后端地址 |
| `RUOYI_USERNAME` | `admin` | UI 和接口共用的登录账号 |
| `RUOYI_PASSWORD` | 本地初始化密码 | 使用环境变量或 Jenkins 凭据覆盖 |
| `RUOYI_LOG_LEVEL` | `INFO` | 可选 `DEBUG`、`INFO`、`WARNING`、`ERROR` |
| `HEADLESS` | `false` | 设为 `true` 时启用 Chrome 新无头模式，窗口大小为 1920 × 1080 |
| `KEEP_API_TEST_DATA` | 默认清理 | 设为 `1` 仅保留 `api_user_data` 创建的用户，用 `-s` 查看用户名及 ID。其他 fixture 仍会执行清理 |

PowerShell 示例，设置仅作用于当前进程及其子进程。

```powershell
$env:RUOYI_BASE_URL = "http://localhost:8081"
$env:RUOYI_API_BASE_URL = "http://localhost:8080"
$env:HEADLESS = "true"
$env:KEEP_API_TEST_DATA = "0"
```

### 基础数据

- 页面查询和表单用例会使用 `admin`、普通角色（权限字符 `common`）、测试角色、研发部门、项目经理和普通员工。部门测试依赖名称唯一的“研发部门”，岗位查询从初始列表读取“项目经理”的编码。
- [ApiUserFactory](factories/api_user_factory.py) 默认关联部门 ID `103`、岗位 ID `2`、角色 ID `2`。[新增用户用例](tests/api/test_api_user_create.py) 也会核对这些值。[部门工厂](factories/api_dept_factory.py)、[部门 fixture](tests/api/conftest.py) 和[部门测试](tests/api/test_api_dept.py) 多处使用 `103` 作为上级部门。可运行 `python api_relation_demo.py` 核对本地 ID 和名称，环境不同时需同步调整这些引用。
- [角色菜单测试](tests/api/test_api_role_menu.py) 按名称查找“用户管理”和“角色管理”，[数据权限测试](tests/api/test_api_role_data_scope.py) 按名称查找“研发部门”。测试账号需要能读取这些节点并管理临时角色、菜单授权和用户关联。
- 增删改会写入真实的测试数据库。请使用独立测试环境，保留既有基础数据。[删除不存在用户的用例](tests/api/test_api_user_delete.py) 会向固定用户 ID `999999999` 发送删除请求，运行前请确认该 ID 未被占用。

## 运行命令

### 按测试范围选择

所有命令在项目根目录执行。`-o addopts=` 覆盖 [pytest.ini](pytest.ini) 的默认运行参数，适合快速检查和调试。需要 Allure 结果时使用下方的完整回归命令。

| 目标 | 命令 | 选中 |
| --- | --- | ---: |
| 登录和退出冒烟 | `python -m pytest -o addopts= -q -m smoke` | 2 |
| 框架单元测试 | `python -m pytest -o addopts= -q -m unit` | 13 |
| 纯 API | `python -m pytest -o addopts= -v tests/api -k "not api_ui"` | 111 |
| API + UI 混合 | `python -m pytest -o addopts= -v tests/api -k api_ui` | 2 |
| 全部 API 标记 | `python -m pytest -o addopts= -v -m api` | 113 |
| 五个页面模块 | `python -m pytest -o addopts= -v -m ui` | 99 |
| 业务回归 | `python -m pytest -o addopts= -v -m regression` | 212 |
| 全部日常测试 | `python -m pytest -o addopts= -v -m "unit or regression"` | 225 |

**无浏览器环境请用 `tests/api -k "not api_ui"`。** `-m api` 会额外选中两条需要 Chrome 的混合测试。两条冒烟用例也同时标记了 `api` 和 `regression`，表中各行不能直接相加。

### 按模块运行纯 API

| 模块 | 命令 | 选中 |
| --- | --- | ---: |
| 登录认证与权限 | `python -m pytest -o addopts= -q tests/api -k "test_api_login or test_api_logout or test_api_token or test_api_permission"` | 10 |
| 用户管理 | `python -m pytest -o addopts= -q tests/api -k "test_api_user and not test_api_permission"` | 28 |
| 岗位管理 | `python -m pytest -o addopts= -q tests/api -k test_api_post` | 23 |
| 角色管理 | `python -m pytest -o addopts= -q tests/api -k test_api_role` | 34 |
| 部门管理 | `python -m pytest -o addopts= -q tests/api/test_api_dept.py` | 16 |

`-k` 会同时匹配文件名和测试函数名。单独使用 `-k test_api_user` 会多选 [test_api_user_without_role_permission_denied](tests/api/test_api_permission.py)，上表把这条用例归入认证与权限。

```powershell
# 只核对用例清单和数量，不发送请求
python -m pytest -o addopts= --collect-only -q tests/api -k "not api_ui"

# 串行运行全部纯 API 用例，单独保存并查看 Allure 结果
python -m pytest tests/api -k "not api_ui" --alluredir=reports/allure-api-regression
allure serve reports/allure-api-regression
```

### 完整回归与单条复跑

```powershell
# 按 Jenkins 的范围运行，并在默认目录生成 Allure 原始结果
python -m pytest --ignore=tests/test_allure_demo.py

# 单独复跑角色权限修改，结果放到独立目录
python -m pytest tests/test_role.py::test_edit_role_menu_permissions --alluredir=reports/role-rerun

# 查看 fixture 的准备与清理顺序
python -m pytest -o addopts= -v --setup-show tests/api/test_api_ui_user_update.py
```

默认参数为 `-v --tb=short --alluredir=reports/allure-results --clean-alluredir`。每轮开始时会清空指定的结果目录。要保留前一轮数据，请换用新的 `--alluredir`。

直接执行 `python -m pytest` 会收集故意失败的截图演示。配置已注册 `demo`，但演示函数没有使用该标记，因此 Jenkins 按文件排除。根目录的 `*_demo.py` 练习脚本位于默认收集目录 `tests/` 之外。

### 并行执行

```powershell
python -m pytest -o addopts= -q -m unit -n 2
```

这条命令使用两个 worker 运行单元测试。业务测试通过唯一名称区分记录，但仍共享若依数据库。部分用例会比较操作前后的完整列表或部门树快照，其他 worker 同时写入可能改变基线。当前 Jenkins 完整回归采用串行执行。并行机制见 [pytest-xdist](https://github.com/pytest-dev/pytest-xdist)。

## 框架与执行链路

### 代码导航

| 入口 | 主要职责 |
| --- | --- |
| [pytest.ini](pytest.ini) · [requirements.txt](requirements.txt) | 测试发现规则、标记、默认报告参数和依赖范围 |
| [config/settings.py](config/settings.py) · [data/login_data.yaml](data/login_data.yaml) | 前后端地址、登录配置、日志级别、异常登录数据与预期提示 |
| [根目录 conftest.py](conftest.py) | 创建和释放浏览器，提供已登录的会话，记录测试阶段与诊断附件 |
| [tests/conftest.py](tests/conftest.py) · [tests/api/conftest.py](tests/api/conftest.py) | 前者提供四个管理页面，后者管理接口认证、临时用户、岗位、角色和部门的创建与清理 |
| [pages/](pages/) · [components/ui_components.py](components/ui_components.py) | 页面定位和业务操作，复用菜单导航、消息提示、下拉选项、表格等待及字段错误定位 |
| [BaseApi](api/base_api.py) · [LoginApi](api/login_api.py) | 统一发送请求，管理登录、退出及 Session 认证头 |
| [UserApi](api/user_api.py) · [PostApi](api/post_api.py) · [RoleApi](api/role_api.py) · [DeptApi](api/dept_api.py) | 封装四个管理模块的接口，返回 HTTP 响应供用例断言 |
| [页面数据工厂](factories/data_factory.py) · [用户](factories/api_user_factory.py) · [岗位](factories/api_post_factory.py) · [角色](factories/api_role_factory.py) · [部门](factories/api_dept_factory.py) | 生成页面表单数据和各模块的 API 请求数据，用唯一名称或编码区分临时记录 |
| [tests/](tests/) · [tests/api/](tests/api/) · [tests/unit/](tests/unit/) | 场景编排、业务断言、数据清理及框架单元测试 |
| [utils/](utils/) | YAML 安全读取、Allure 用例装饰器和滚动日志 |

### 一次 pytest 运行

```mermaid
flowchart TD
    A["命令行或 Jenkins"] --> B["pytest 按配置收集和筛选用例"]
    B --> C["setup · 按依赖准备 fixture"]
    C --> D["call · 执行场景和断言"]
    D --> E["teardown · 清理数据与释放资源"]
    C --> F["pytest_runtest_makereport"]
    D --> F
    E --> F
    F --> G["阶段日志与失败附件"]
    G --> H["Allure 测试结果"]
    E --> I["pytest 退出码"]
```

1. **收集用例**。pytest 从 `tests/` 查找 `test_*.py`，展开参数化场景，再应用路径、`-m` 标记和 `-k` 名称过滤。页面登录异常用例读取 YAML，接口登录异常用例通过 `pytest.mark.parametrize` 组合用户名和密码场景。
2. **准备依赖**。pytest 根据测试函数的参数递归解析 fixture。页面用例按需打开浏览器，接口用例创建 Session，混合用例同时使用两条依赖链。单元测试用 Mock 代替真实浏览器。
3. **执行断言**。页面对象和接口客户端返回实际值，用例将它们与预期值比较。测试会按场景检查提示、列表、重开表单后的回显或接口详情。
4. **释放资源**。已建立的 fixture 按依赖关系逆序释放。测试中途断言失败时，已进入的清理逻辑仍会执行。每个阶段分别记录结果，所以用例正文通过后也可能出现清理错误。

### Web UI 链路

以 [角色管理](tests/test_role.py) 为例，`driver` 创建 Chrome，`logged_in_driver` 调用 [LoginPage](pages/login_page.py) 登录并等待 `/index` 与导航栏出现。随后 `role_page` 打开系统管理下的角色管理页，返回 [RolePage](pages/role_page.py)。

- [BasePage](pages/base_page.py) 默认显式等待 20 秒。`click()` 遇到元素失效或点击被遮挡时重新定位。`wait_until()` 超时后补充页面类、等待条件、超时时间和可用的定位器信息。
- [UIComponents](components/ui_components.py) 处理多个页面共有的交互。例如选择下拉项时只点击唯一可见、可用的选项，再等待输入框显示预期值。
- `test_edit_role_menu_permissions` 创建临时角色，取消“角色管理”节点，检查“用户管理”仍选中且父节点半选。保存并重新打开弹窗后，再次核对两个子节点。最后由 `auto_role_data` 清理角色，`driver` 退出 Chrome。

### 接口链路

[BaseApi](api/base_api.py) 拼接请求地址，复用 `requests.Session`，默认请求超时为 10 秒。[login_api](tests/api/conftest.py) 按用例创建已认证的 Session，业务客户端共享该会话，用例结束后关闭。验证退出或切换用户身份时，测试会另外创建独立的 Session。

| 场景 | 关键请求 | 验证方法 |
| --- | --- | --- |
| [登录与退出](tests/api/test_api_logout.py) | `POST /login`、`POST /logout`、`GET /system/user/list` | 登录后将 Bearer Token 写入请求头。退出后检查客户端已清除认证头，再用另一会话携带旧 Token 请求列表，预期业务码为 `401` |
| [访问权限](tests/api/test_api_permission.py) | `GET /system/user/list` | 管理员与无角色用户分别登录，访问同一接口，预期业务码分别为 `200` 和 `403` |
| [用户关联](tests/api/test_api_user_detail.py) | `POST /system/user`、`GET /system/user/list`、`GET /system/user/{userId}` | 创建用户后按用户名精确匹配 ID，核对详情中的 `data.deptId` 及响应顶层的 `postIds` 和 `roleIds` |
| [岗位批量删除](tests/api/test_api_post_delete.py) | `DELETE /system/post/{postIds}`、`GET /system/post/{postId}` | 创建三个岗位并将其中一个分配给用户。批量删除被拒后，逐个确认岗位都还存在，再检查用户与岗位的关联 |
| [角色数据权限](tests/api/test_api_role_data_scope.py) | `PUT /system/role/dataScope`、`GET /system/role/{roleId}`、`GET /system/role/deptTree/{roleId}` | 对照 `dataScope` 和部门树的 `checkedKeys`，验证五种权限配置，以及从自定义切换到本部门时旧关联已清空 |
| [部门子树迁移](tests/api/test_api_dept.py) | `PUT /system/dept`、`GET /system/dept/{deptId}` | 迁移后检查父部门 ID，逐层回查移动节点、子部门和孙部门的 `ancestors`，确认祖先路径已更新 |

当前若依环境会以 HTTP `200` 返回部分业务错误。排查认证或权限用例时，需要同时查看响应 JSON 中的 `code` 和 `msg`。例如，旧 Token 对应 `401`，已登录但无权访问对应 `403`。

### API + UI 混合链路

[修改昵称用例](tests/api/test_api_ui_user_update.py) 同时请求 `user_api`、`api_user_data`、`logged_in_driver`。前两个 fixture 在同一条测试中共享认证 Session。浏览器独立登录，两个会话通过同一个临时用户名关联。

```mermaid
sequenceDiagram
    participant T as pytest 与 fixture
    participant A as 若依 API
    participant U as Chrome 与用户管理页
    T->>A: POST /login
    A-->>T: Token 写入 Session
    T->>A: 创建用户，按唯一用户名查询
    A-->>T: userId 和用户记录
    T->>U: 登录并等待后台首页
    T->>A: PUT /system/user 修改昵称
    T->>A: 按 userId 查询详情
    A-->>T: 返回更新后的 nickName
    T->>U: 进入用户管理，按 userName 搜索
    U-->>T: 返回目标行显示的昵称
    T->>T: 逐一核对接口值和页面值
    T->>U: 关闭浏览器
    T->>A: 默认按 userId 删除，回查确认
    T->>T: 关闭 Session
```

如果详情中的昵称已更新而页面断言失败，可从 [UserPage.get_user_nickname](pages/user_page.py) 检查页面读取过程。该方法先按用户名定位数据行，再读取第 4 列，避免把其他用户的昵称当作本次结果。

### 数据隔离与清理

| 场景 | 如何识别数据 | 测试结束时的操作 |
| --- | --- | --- |
| 用户、角色 | UUID 后缀与 `auto_`、`auto_role_` 前缀 | 检查前缀，关闭遗留弹窗，按名称查询并清理仍存在的目标记录 |
| 岗位批量删除 | 同一批 3 条岗位使用共同编码前缀，每条有独立序号 | 按编码和名称逐条核实，逆序清理残留岗位 |
| 部门树 | 注册部门名、上级部门和负责人，保存操作前的层级快照 | `dept_validation_scope` 逆序清理，汇总清理异常并对照快照，验证其他部门未受影响 |
| API 用户 | `api_` 用户名和查到的 `userId` | `api_user_data` 优先按 ID 删除并回查列表。未取得 ID 时按唯一用户名回查。主动删除、批量删除和无角色用户使用专门的 fixture |
| API 岗位 | 岗位编码和 `postId` | `create_api_post` 先查详情，已删除则跳过，否则删除并回查详情 |
| API 角色 | 原始角色名和 `roleId` | `create_api_role` 按 ID 清理，改名后仍可定位。回查时确认详情为空或 `delFlag` 为 `2` |
| API 部门 | 部门名、上级部门和 `deptId` | `create_api_dept` 逆序清理同一用例中依次创建的父子部门，删除后从列表核对 ID |

[岗位、角色和部门的创建 fixture](tests/api/conftest.py) 通过 `request.addfinalizer` 注册清理函数。一次测试可以创建多条记录，清理时按注册顺序逆序执行。排查残留数据时，可用 `--setup-show` 查看 fixture 的执行顺序。

## Jenkins 持续集成

### CI/CD 自动化测试执行链路

本机使用 Windows 上的 Jenkins Freestyle 任务 `ruoyi-web-auto-test`。任务配置保存在 Jenkins 中，仓库提供测试代码和 pytest 配置。当前 CI/CD 链路覆盖**获取已提交代码、准备环境、执行自动化测试、发布并归档测试报告**。若依服务在构建前独立启动，应用打包和生产部署属于链路之外的工作。

```mermaid
flowchart TD
    A["本地 Git · main 已提交版本"] --> B["Jenkins · 立即构建"]
    B --> C["批处理 1 · 同步到独立工作区"]
    C --> D["批处理 2 · 创建或复用虚拟环境"]
    D --> E["批处理 3 · 探测前后端，串行执行 pytest"]
    E --> F["pytest 退出码"]
    E --> G["reports/allure-results"]
    F --> H["记录构建成功或失败"]
    G --> I["构建后操作 · Allure Report"]
    I --> J["生成 allure-report 并归档"]
    H --> K["构建详情与控制台输出"]
    J --> K
```

### 触发与执行

当前任务按需点击 **立即构建**，同一任务的构建串行执行。源码管理选项为 `None`，Git 操作由第一个 Windows 批处理完成。本地提交决定 Jenkins 能检出的版本，尚未提交的编辑只存在于开发目录。

| 步骤 | 实际行为 | 从哪里确认 |
| --- | --- | --- |
| 1. 同步代码 | 检查 Git 和本地仓库，在 `%WORKSPACE%` 中初始化或复用 Git 仓库，将 `origin` 指向本地项目，执行 `fetch --no-tags origin main` 和 `checkout -B main FETCH_HEAD` | 控制台的 `git log -1 --oneline` 应与目标提交一致 |
| 2. 准备环境 | 检查基础 Python，首次创建 `%WORKSPACE%\.venv`。缺少 `dependencies_installed.txt` 时安装依赖并写入标记，每轮执行 `pip check` | 查看 Python 版本、安装或复用信息、依赖检查结果 |
| 3. 服务探测 | 使用 curl 访问 `localhost:8081` 和 `localhost:8080`，打印前后端 HTTP 状态 | 探测仅输出状态码，实际登录和业务可用性由后续测试确认 |
| 4. 运行回归 | 从工作区的虚拟环境启动 pytest，排除失败演示，显式指定 Allure 结果目录 | 控制台检查收集条数、异常和末尾汇总。pytest 非零退出时批处理返回 1 |
| 5. 发布报告 | Allure Report 构建后操作按 `ALWAYS` 策略尝试生成报告，结果策略为 `LEAVE_AS_IS` | 在对应构建查看 Allure Report、控制台输出和归档文件 `allure-report.zip` |

### 在 Windows 节点复现

在 Jenkins 新建自由风格项目，准备可访问本地 Git 仓库的执行账号，并确认 Git、Python、curl、Chrome 及若依服务可用。下方为三个 **Execute Windows batch command** 步骤的可迁移示例。将示例中的仓库与程序路径替换为执行节点的实际路径。每个步骤单独设置所需变量，工作区使用 Jenkins 提供的 `%WORKSPACE%`。

<details>
<summary>步骤 1 · 从本地 Git 仓库同步 main</summary>

```bat
@echo off
set "GIT=C:\Program Files\Git\cmd\git.exe"
set "REPO=D:\projects\ruoyi-web-auto-starter"
"%GIT%" --version || exit /b 1
if not exist "%REPO%\.git" exit /b 1
if not exist "%WORKSPACE%\.git" (
    "%GIT%" init "%WORKSPACE%" || exit /b 1
)
"%GIT%" -C "%WORKSPACE%" remote get-url origin >nul 2>&1
if errorlevel 1 (
    "%GIT%" -C "%WORKSPACE%" remote add origin "%REPO%" || exit /b 1
) else (
    "%GIT%" -C "%WORKSPACE%" remote set-url origin "%REPO%" || exit /b 1
)
"%GIT%" -C "%WORKSPACE%" fetch --no-tags origin main || exit /b 1
"%GIT%" -C "%WORKSPACE%" checkout -B main FETCH_HEAD || exit /b 1
"%GIT%" -C "%WORKSPACE%" log -1 --oneline
```

</details>

<details>
<summary>步骤 2 · 准备虚拟环境和依赖</summary>

```bat
@echo off
set "BASE_PYTHON=C:\Python314\python.exe"
set "VENV=%WORKSPACE%\.venv"
set "PYTHON=%VENV%\Scripts\python.exe"
set "MARKER=%VENV%\dependencies_installed.txt"
if not exist "%BASE_PYTHON%" exit /b 1
if not exist "%PYTHON%" (
    "%BASE_PYTHON%" -m venv "%VENV%" || exit /b 1
)
if not exist "%MARKER%" (
    "%PYTHON%" -m pip install -r "%WORKSPACE%\requirements.txt" || exit /b 1
    echo Installed>"%MARKER%"
)
"%PYTHON%" --version
"%PYTHON%" -m pip check || exit /b 1
```

标记文件只记录依赖已初始化。更新 `requirements.txt` 后，在 Jenkins 工作区重新运行安装命令，或移除该工作区的依赖标记后重新构建。`pip check` 检查已安装包的依赖关系，无法代替这一步。

</details>

<details>
<summary>步骤 3 · 探测若依服务并执行完整回归</summary>

```bat
@echo off
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "HEADLESS=true"
set "PYTHON=%WORKSPACE%\.venv\Scripts\python.exe"
cd /d "%WORKSPACE%" || exit /b 1
if not exist "%PYTHON%" exit /b 1

curl -s -o nul -w "Frontend HTTP: %%{http_code}\n" http://localhost:8081
curl -s -o nul -w "Backend HTTP: %%{http_code}\n" http://localhost:8080

"%PYTHON%" -X utf8 -m pytest -s -v -o addopts= ^
    --alluredir=reports/allure-results ^
    --clean-alluredir ^
    --ignore=tests/test_allure_demo.py
if errorlevel 1 exit /b 1
exit /b 0
```

当前本机任务写入的是 `RUOYI_HEADLESS=1`，而 [driver fixture](conftest.py) 只读取 `HEADLESS` 并判断其值是否为 `true`。上面的复现示例使用代码实际识别的写法。若更换服务地址，需同时调整探测地址和若依环境变量。

</details>

### 发布与验收

在 Jenkins 的 **构建后操作 → Allure Report** 中选择名为 `Allure` 的命令行工具，Results 路径填写 `reports/allure-results`，输出目录为 `allure-report`。两个路径均相对于 Jenkins 工作区。插件负责调用报告工具并归档，配置方法见 [Allure 官方 Jenkins 集成文档](https://allurereport.org/docs/integrations-jenkins/)。

判断一次构建是否通过时，同时核对提交号、pytest 末尾汇总和 Jenkins 最终状态。以 2026 年 12 月 18 日运行的 `b0a0672` 为例。

| 构建 | 范围 | 已核实的记录 |
| --- | --- | --- |
| #17 | 13 条单元测试，加上接口新增用户、页面登录、已知用户查询 | 16 条全部通过，Allure CLI 3.33.0 生成报告并归档，Jenkins 状态为 `SUCCESS` |
| #18 | 当时的完整回归 | 控制台显示 `collected 118 items`，对应提交 `b0a0672` 的用例规模 |

当前版本使用相同的 `--ignore=tests/test_allure_demo.py` 过滤条件可收集 **225 条**。可在目标提交上运行 `python -m pytest -o addopts= --collect-only -q --ignore=tests/test_allure_demo.py` 复核。

## 报告与排障

### 本地查看 Allure

用 `python -m pytest --ignore=tests/test_allure_demo.py` 生成原始结果后，可按需选择以下方式。本地命令以 Allure CLI 2.46.2 为例，需安装可用的 Java 运行环境。

```powershell
# 临时启动报告服务
allure serve reports/allure-results

# 或生成静态报告后再打开
allure generate reports/allure-results --clean -o reports/allure-report
allure open reports/allure-report
```

| 位置 | 内容 |
| --- | --- |
| `reports/allure-results/` | 默认回归的用例 JSON、fixture 容器与附件，供 CLI 或 Jenkins 读取 |
| `reports/allure-api-regression/` | [纯 API 回归命令](#按模块运行纯-api)单独指定的 Allure 原始结果目录 |
| `reports/allure-report/` | 上方本地生成命令输出的 HTML 报告 |
| `reports/screenshots/` | 失败截图，文件名含用例标识、失败阶段和时间戳 |
| `logs/automation.log` | 用例阶段、耗时、接口请求和响应状态。[日志工具](utils/logger.py) 按 5 MiB 滚动，最多保留 5 份备份 |

### 从失败阶段定位问题

[pytest_runtest_makereport](conftest.py) 记录 `setup`、`call`、`teardown` 的结果和耗时。失败时附加异常文本，对配置中的登录密码进行替换。若准备或执行阶段已有浏览器，还会尝试截屏、读取标题，并记录去掉查询参数和片段的 URL。清理阶段优先查看异常文本和具体 fixture 的诊断信息。

| 现象 | 建议检查 |
| --- | --- |
| `setup` 登录失败 | 核对当前执行账号的环境变量、验证码设置、前端代理及后端地址。接口用例同时查看业务码和 `msg` |
| 只运行接口却启动了 Chrome | 检查是否用了 `-m api`。纯接口回归使用 `tests/api -k "not api_ui"` |
| 角色菜单或部门树找不到目标节点 | 核对测试账号可见的[基础数据](#基础数据)，确认菜单名称、部门名称与 ID 符合当前环境 |
| 接口详情正确，页面仍找不到用户 | 先核对前后端是否连接同一套数据，再看页面账号的数据权限、查询关键字、表格刷新和目标行定位 |
| `call` 等待超时 | 对照截图、页面 URL、等待条件和定位器，检查弹窗是否打开、表格是否完成加载或元素是否被遮挡 |
| `teardown` 报错 | 按用户名、岗位编码或部门层级检查清理日志，确认是否有残留数据、子节点依赖或并发改动 |
| 本地能运行，Jenkins 找不到包或浏览器 | 核对工作区提交、虚拟环境解释器、依赖标记、服务账号的驱动访问权限和 `HEADLESS` 设置 |
| 报告为空或仍显示上次结果 | 对照本次构建是否执行到 pytest、JSON 生成时间，以及插件 Results 路径是否对应本次工作区 |

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.
