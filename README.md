# 🐜 xueqiu-crawler

[![CI](https://github.com/yourusername/xueqiu-crawler/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/xueqiu-crawler/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

雪球网数据爬虫，支持Cookie认证、三层递归爬取、CSV标准化输出。

## ✨ 特性

- **Cookie认证**：支持雪球网登录Cookie，保持会话状态
- **三层递归爬取**：分组 → 用户 → 帖子，完整数据链路
- **CSV标准化输出**：8个标准字段，便于数据分析
- **股票筛选**：支持指定股票代码过滤（如SH688598）
- **混合技术栈**：aiohttp异步 + Playwright浏览器自动化
- **现代化CLI**：Typer + Rich，美观的命令行界面
- **配置驱动**：Hydra配置管理，灵活调整参数
- **生产就绪**：完善的错误处理、重试机制、日志系统

## 📦 安装

### 使用 Poetry（推荐）

```bash
# 克隆项目
git clone https://github.com/yourusername/xueqiu-crawler.git
cd xueqiu-crawler

# 安装依赖
poetry install

# 激活虚拟环境
poetry shell
```

### 使用 pip

```bash
pip install xueqiu-crawler
```

## 🚀 快速开始

### 基本爬取

```bash
# 爬取SH688598相关帖子（默认配置）
xueqiu-crawler crawl

# 指定股票代码
xueqiu-crawler crawl --stock SH600000

# 指定爬取深度
xueqiu-crawler crawl --depth 2
```

### 查看数据统计

```bash
# 查看爬取数据统计
xueqiu-crawler stats
```

### 配置Cookie认证

1. 登录雪球网，导出Cookie为JSON格式
2. 创建 `cookies.json` 文件
3. 在配置中指定Cookie文件路径

```yaml
# config/config.yaml
auth:
  cookie_file: "cookies.json"
  login_required: true
```

## 📊 输出格式

默认输出到 `data/posts.csv`，包含8个标准字段：

| 字段 | 说明 | 示例 |
|------|------|------|
| `title` | 帖子标题 | "SH688598投资分析" |
| `link` | 帖子链接 | "https://xueqiu.com/post/123456" |
| `author` | 作者 | "投资达人" |
| `publish_time` | 发布时间 | "2024-01-01T12:00:00" |
| `summary` | 摘要 | "本文分析SH688598的投资价值..." |
| `full_text` | 全文 | 完整的帖子内容 |
| `reply_count` | 回复数 | 25 |
| `like_count` | 点赞数 | 150 |

## ⚙️ 配置说明

### 主要配置项

```yaml
# config/config.yaml
crawler:
  strategy: "hybrid"      # api, browser, hybrid
  max_depth: 3            # 爬取深度 (1-3)
  max_concurrent: 10      # 最大并发数
  
storage:
  backend: "csv"          # csv, sqlite
  csv_path: "data/posts.csv"
  use_cache: true
  
filters:
  target_stock: "SH688598"  # 目标股票代码
  min_replies: 0           # 最小回复数
  min_likes: 0            # 最小点赞数
```

### 使用配置文件

```bash
xueqiu-crawler crawl --config config/config.yaml
```

## 🏗️ 项目结构

```
xueqiu-crawler/
├── src/xueqiu_crawler/     # 源代码
│   ├── core/              # 核心模块
│   ├── storage/           # 存储模块 (CSV+SQLite)
│   ├── api/               # API客户端
│   ├── browser/           # 浏览器自动化
│   ├── cli/               # 命令行界面
│   ├── config/            # 配置管理
│   ├── models/            # 数据模型
│   └── utils/             # 工具函数
├── config/                # 配置文件
├── tests/                 # 测试代码
├── docs/                  # 文档
├── examples/              # 使用示例
└── scripts/               # 辅助脚本
```

## 🔧 开发

### 设置开发环境

```bash
# 安装开发依赖
poetry install --with dev

# 安装pre-commit钩子
pre-commit install

# 运行测试
pytest tests/ -v

# 代码格式化
black src tests
ruff check --fix src tests
```

### 运行示例

```bash
# 运行Python示例
python examples/basic_usage.py

# 运行CLI示例
poetry run xueqiu-crawler crawl --depth 1 --quiet
```

## 📈 性能优化

- **异步并发**：使用aiohttp实现高并发请求
- **智能缓存**：避免重复爬取相同内容
- **连接池**：复用HTTP连接，减少开销
- **流式处理**：大数据量时避免内存溢出

## 🤝 贡献

欢迎贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [雪球网](https://xueqiu.com) - 数据来源
- [aiohttp](https://docs.aiohttp.org/) - 异步HTTP客户端
- [Playwright](https://playwright.dev/) - 浏览器自动化
- [Typer](https://typer.tiangolo.com/) - 命令行界面
- [Rich](https://rich.readthedocs.io/) - 终端美化
- [Hydra](https://hydra.cc/) - 配置管理

## 📞 支持

- 问题报告: [GitHub Issues](https://github.com/yourusername/xueqiu-crawler/issues)
- 功能请求: [GitHub Discussions](https://github.com/yourusername/xueqiu-crawler/discussions)
- 文档: [docs/](docs/)

---

**提示**: 请遵守雪球网的使用条款，合理使用爬虫功能。