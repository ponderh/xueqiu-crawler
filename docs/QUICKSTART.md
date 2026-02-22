# 快速开始

## 安装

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
# 安装
pip install xueqiu-crawler

# 或者从源码安装
pip install -e .
```

## 基本使用

### 1. 简单爬取

```bash
# 爬取SH688598相关帖子（默认配置）
xueqiu-crawler crawl

# 指定股票代码
xueqiu-crawler crawl --stock SH600000

# 指定爬取深度
xueqiu-crawler crawl --depth 2
```

### 2. 查看统计数据

```bash
# 查看数据统计
xueqiu-crawler stats
```

### 3. 查看配置

```bash
# 显示当前配置
xueqiu-crawler config-show
```

## 配置文件

创建配置文件 `config/config.yaml`：

```yaml
crawler:
  strategy: "hybrid"
  max_depth: 3
  max_concurrent: 10
  
storage:
  backend: "csv"
  csv_path: "data/posts.csv"
  
filters:
  target_stock: "SH688598"
  min_replies: 0
  min_likes: 0
```

使用配置文件：

```bash
xueqiu-crawler crawl --config config/config.yaml
```

## Cookie认证

### 1. 导出Cookie

1. 登录雪球网
2. 使用浏览器开发者工具导出Cookie
3. 保存为JSON格式

### 2. 配置Cookie

创建 `cookies.json`：

```json
{
  "xq_a_token": "your_token_here",
  "other_cookies": "values"
}
```

更新配置文件：

```yaml
auth:
  cookie_file: "cookies.json"
  login_required: true
```

## 输出格式

### CSV输出

默认输出到 `data/posts.csv`，包含8个字段：

| 字段 | 说明 |
|------|------|
| title | 帖子标题 |
| link | 帖子链接 |
| author | 作者 |
| publish_time | 发布时间 |
| summary | 摘要 |
| full_text | 全文 |
| reply_count | 回复数 |
| like_count | 点赞数 |

### 自定义输出

```bash
# 指定输出格式
xueqiu-crawler crawl --format csv
```

## 高级功能

### 批量爬取

```bash
# 爬取多个股票
for stock in SH688598 SH600000 SZ000001; do
  xueqiu-crawler crawl --stock $stock --quiet
done
```

### 定时任务

使用cron定时爬取：

```bash
# 每天上午9点爬取
0 9 * * * cd /path/to/xueqiu-crawler && poetry run xueqiu-crawler crawl --quiet
```

## 故障排除

### 常见问题

1. **爬取失败**
   - 检查网络连接
   - 验证Cookie是否有效
   - 检查目标股票代码格式

2. **数据不完整**
   - 增加爬取深度 `--depth 3`
   - 调整并发数 `--config` 中设置 `max_concurrent`

3. **性能问题**
   - 减少并发数
   - 使用缓存功能

### 获取帮助

```bash
# 查看帮助
xueqiu-crawler --help

# 查看命令帮助
xueqiu-crawler crawl --help
```

## 下一步

- 查看 [完整文档](API.md)
- 查看 [示例代码](examples/)
- 查看 [贡献指南](CONTRIBUTING.md)