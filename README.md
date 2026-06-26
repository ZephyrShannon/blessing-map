# 祝福地图 (Blessing Map)

一个基于地图的祝福分享应用，用户可以在地图上标记地址、发送祝福、收藏地点，支持三级地图下钻（全国→省份→城市→区县）。

## 📋 功能特性

### 核心功能
- **匿名访问**：未登录用户可以浏览所有地址和地图
- **地址管理**：创建、编辑、删除地址
- **地址收藏**：登录用户可以收藏感兴趣的地址
- **祝福系统**：在地址上发送祝福和回复
- **点赞功能**：对祝福进行点赞

### 地图功能
- **全国地图**：显示各省份地址分布
- **省份地图**：点击省份查看城市分布
- **城市地图**：点击城市查看区县分布
- **区县列表**：点击区县查看该区域所有地址（支持搜索和分页）
- **在线地图数据**：自动从阿里云DataV获取最新地图数据

### 用户系统
- **邮箱注册**：使用邮箱和密码注册
- **邮箱验证**：注册后发送验证邮件
- **微信登录**：支持微信扫码登录（需配置）
- **匿名操作**：未登录用户可以浏览和发送祝福

## 🛠️ 技术栈

### 后端
- **FastAPI** 0.115.0 - 现代Web框架
- **SQLAlchemy** 2.0.31 - ORM框架
- **SQLite** - 数据库（可切换至PostgreSQL/MySQL）
- **Redis** - Session存储
- **Alembic** - 数据库迁移
- **Pydantic** - 数据验证

### 前端
- **Vue 3** 3.5.13 - 渐进式JavaScript框架
- **Vite** 6.3.5 - 下一代前端构建工具
- **Vue Router** 4.6.4 - 路由管理
- **Pinia** 2.3.1 - 状态管理
- **ECharts** 6.1.0 - 地图可视化
- **Element Plus** 2.14.2 - UI组件库
- **Axios** 1.18.1 - HTTP客户端

## 📦 项目结构

```
dao_web/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── api/            # API路由
│   │   │   ├── auth.py         # 认证相关
│   │   │   ├── addresses.py    # 地址管理
│   │   │   ├── blessings.py    # 祝福系统
│   │   │   ├── favorites.py    # 收藏功能
│   │   │   ├── persons.py      # 人员管理
│   │   │   └── users.py        # 用户管理
│   │   ├── core/           # 核心配置
│   │   │   ├── config.py       # 配置管理
│   │   │   └── security.py     # 安全工具
│   │   ├── db/             # 数据库
│   │   │   ├── models/         # 数据模型
│   │   │   └── session.py      # 数据库会话
│   │   ├── schemas/        # Pydantic模型
│   │   ├── utils/          # 工具函数
│   │   │   ├── email.py        # 邮件发送
│   │   │   └── wechat.py       # 微信API
│   │   └── main.py         # 应用入口
│   ├── alembic/            # 数据库迁移
│   └── requirements.txt    # Python依赖
├── src/                     # 前端源码
│   ├── api/                # API调用
│   ├── components/         # 组件
│   ├── views/              # 页面
│   │   ├── Home.vue            # 首页（地图）
│   │   ├── Login.vue           # 登录页
│   │   ├── Register.vue        # 注册页
│   │   ├── AddressDetail.vue   # 地址详情
│   │   └── Profile.vue         # 个人中心
│   ├── stores/             # 状态管理
│   ├── router/             # 路由配置
│   └── main.js             # 入口文件
├── public/                  # 静态资源
│   └── map/                # 地图数据
│       └── china.json          # 全国地图
└── package.json            # Node依赖
```

## ⚙️ 配置说明

### 环境变量配置

创建 `backend/.env` 文件：

```bash
# 数据库配置
DATABASE_URL=sqlite:///./app.db

# Redis配置（用于Session存储）
REDIS_URL=redis://localhost:6379/0

# 安全密钥（请修改为随机字符串）
SECRET_KEY=your-secret-key-change-this

# 微信登录配置（可选）
WECHAT_APP_ID=
WECHAT_APP_SECRET=
WECHAT_REDIRECT_URI=http://localhost:8000/api/auth/wechat/callback

# 邮件配置（可选）
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=
SMTP_FROM_EMAIL=

# Session过期时间（秒）
SESSION_EXPIRE_TIME=86400
```

### 数据库初始化

```bash
cd backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库
alembic upgrade head
```

## 🚀 部署与启动

### 开发环境

#### 1. 启动后端服务

```bash
cd backend

# 激活虚拟环境
source venv/bin/activate  # Windows: venv\Scripts\activate

# 启动服务（端口8000）
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

后端API文档：http://localhost:8000/docs

#### 2. 启动前端服务

```bash
# 安装依赖
npm install

# 启动开发服务器（端口3000）
npm run dev
```

访问：http://localhost:3000

### 生产环境

#### 后端部署

```bash
cd backend

# 激活虚拟环境
source venv/bin/activate

# 使用gunicorn启动（推荐）
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# 或使用uvicorn直接启动
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### 前端部署

```bash
# 构建生产版本
npm run build

# 构建产物在 dist/ 目录
# 可以使用nginx或其他Web服务器托管
```

#### Nginx配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /path/to/dao_web/dist;
        try_files $uri $uri/ /index.html;
    }

    # 后端API代理
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 📡 API接口

### 认证相关
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 邮箱登录
- `POST /api/auth/logout` - 退出登录
- `GET /api/auth/me` - 获取当前用户信息
- `GET /api/auth/verify-email` - 验证邮箱

### 地址管理
- `GET /api/addresses/public` - 获取所有地址（公开）
- `GET /api/addresses` - 获取我的地址（需登录）
- `POST /api/addresses` - 创建地址（需登录）
- `GET /api/addresses/search` - 搜索地址
- `PUT /api/addresses/{id}` - 更新地址（需登录）
- `DELETE /api/addresses/{id}` - 删除地址（需登录）

### 收藏功能
- `POST /api/favorites/{address_id}` - 收藏/取消收藏（需登录）
- `GET /api/favorites` - 获取我的收藏（需登录）
- `GET /api/favorites/{address_id}/check` - 检查是否已收藏（需登录）

### 祝福系统
- `GET /api/blessings/{person_id}` - 获取祝福列表
- `POST /api/blessings/{person_id}` - 发送祝福
- `POST /api/blessings/{id}/like` - 点赞祝福（需登录）
- `POST /api/blessings/{id}/replies` - 回复祝福

## 🗺️ 地图数据

地图数据采用混合加载策略：

1. **本地优先**：优先从 `public/map/` 目录加载
2. **在线备份**：本地没有时从阿里云DataV在线获取
3. **浏览器缓存**：获取后自动缓存到浏览器

### 已预下载的地图
- 全国地图（china.json）
- 部分省份地图（北京、上海、广东、浙江、江苏）
- 部分城市地图（广州、深圳、东莞、佛山、珠海）

### 在线数据源
阿里云DataV GeoJSON API：
```
https://geo.datav.aliyun.com/areas_v3/bound/{adcode}_full.json
```

## 🔐 权限说明

| 操作 | 是否需要登录 |
|------|-------------|
| 浏览地图和地址 | ❌ 不需要 |
| 查看地址详情 | ❌ 不需要 |
| 发送祝福和回复 | ❌ 不需要 |
| 收藏地址 | ✅ 需要 |
| 创建/编辑/删除地址 | ✅ 需要 |
| 点赞祝福 | ✅ 需要 |
| 个人中心 | ✅ 需要 |

## 📝 开发说明

### 添加新的API接口

1. 在 `backend/app/api/` 创建或修改路由文件
2. 在 `backend/app/api/__init__.py` 中导出路由
3. 在 `backend/app/main.py` 中注册路由

### 添加新的页面

1. 在 `src/views/` 创建Vue组件
2. 在 `src/router/index.js` 中添加路由
3. 如需登录验证，添加 `meta: { requiresAuth: true }`

### 数据库迁移

```bash
cd backend

# 创建迁移脚本
alembic revision --autogenerate -m "描述"

# 执行迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

## 🐛 常见问题

### 1. 地图不显示
- 检查浏览器控制台是否有错误
- 确认 `/api/addresses/public` 接口可访问
- 检查地图JSON文件是否存在

### 2. 登录后仍显示未登录
- 检查浏览器Cookie是否启用
- 确认后端CORS配置正确
- 检查Redis服务是否运行

### 3. 邮件发送失败
- 检查SMTP配置是否正确
- 确认邮箱服务商允许SMTP发送
- 查看后端日志获取详细错误

### 4. 微信登录无法使用
- 配置WECHAT_APP_ID和WECHAT_APP_SECRET
- 确保WECHAT_REDIRECT_URI已添加到微信开放平台
- 检查回调地址是否可访问

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📧 联系方式

如有问题，请联系：zephyr.shannon23@gmail.com
