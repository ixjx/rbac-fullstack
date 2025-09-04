# CMDB 开发环境

## 项目启动

```
1. 新建虚拟环境，基于python3.12，fastapi+sqlalchemy+alembic
2. 项目根目录执行pip install -r requirements.txt (依赖参考自fastapi官方文档)
3. .env.example改为.env.dev
4. 项目根目录执行fastapi dev 或 fastapi run

ps: alembic数据库迁移操作时如新建模块需在src/models/__init__.py中导入models （目前所有模块已导入）
alembic revision --autogenerate -m "message" （类似于django的makemigrations）
alembic upgrade head  （类似于django的migrate）
```

## 项目结构

```
cmdb-project
├── alembic/    # alembic数据库迁移工具
├── canal/    # canal CDC数据同步工具
├── src
|   ├── script   # 各种脚本
│   ├── asset    # 资产管理模块
│   ├── core    # 配置模块
│   │   ├── config.py    # 配置文件
│   │   ├── crud.py    # crud工具包
│   │   ├── database.py    # 数据库连接
│   │   └── utils.py    # 通用工具
│   └── device    # 主机设备模块
│   ├── ipdb  # ip管理模块
│   ├── models  # 全局模型
│   │   ├── init.py    # alembic迁移引用所有模型
│   │   ├── base.py    # 全局模型
│   │   └── schemas.py    # 全局schema
│   ├── network    # 网络设备模块
│   └── user    # 用户模块
│       ├── auth.py    # 认证工具
│       ├── models.py    # 用户模块模型
│       ├── router.py    # 用户模块路由
│       └── schemas.py    # 用户模块schema
├── .env.dev    # 测试环境变量
├── .env.prod    # 生产环境变量
├── .gitignore
├── alembic.ini
├── README.md
├── requirements.txt
└── main.py    # fastapi入口文件
```

参考

> [FastApi 最佳实践-中文版](https://hellowac.github.io/fastapi-best-practices-zh-cn/)

项目结构有很多种方式，但最好的结构是一致的、直接的，并且不会令人惊讶的。

很多示例项目和教程倾向于按文件类型（例如 crud、routers、models）划分项目结构，这种方式适用于微服务或业务范围较小的项目。
但对于拥有多个领域和模块的单体应用来说，这种结构就不太合适了。

我发现一种更适合这类场景的结构，它具有更好的可扩展性和可演化性，灵感来自 Netflix 的 Dispatch，并在此基础上做了一些小的改动：

将所有领域模块目录存放于 src 文件夹中

src/ - 应用的最高层级，包含通用模型、配置项和常量等
每个包（模块）都拥有自己的 router、schemas、models 等

当某个模块需要使用其他模块的服务、依赖或常量时——请使用显式模块名进行导入。

```python
from src.core.config import settings
from src.core.database import SessionDep
from src.models.schemas import R
```
