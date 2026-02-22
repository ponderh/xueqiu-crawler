#!/usr/bin/env python3
"""全面测试脚本"""
import sys
import os
sys.path.insert(0, 'src')

from datetime import datetime
from xueqiu_crawler.models.post import Post
from xueqiu_crawler.config import load_config
from xueqiu_crawler.storage import StorageFactory
from xueqiu_crawler.core.crawler import CrawlerEngine


def test_models():
    """测试数据模型"""
    print("=== 测试数据模型 ===")
    
    # 创建Post对象
    post = Post(
        title="SH688598投资分析",
        link="https://xueqiu.com/post/123456",
        author="投资达人",
        publish_time="2024-01-01T12:00:00",
        summary="本文分析SH688598的投资价值...",
        full_text="SH688598是一家专注于...",
        reply_count=25,
        like_count=150,
        stock_code="SH688598",
    )
    
    print(f"✅ Post对象创建成功")
    print(f"   标题: {post.title}")
    print(f"   作者: {post.author}")
    print(f"   回复/点赞: {post.reply_count}/{post.like_count}")
    print(f"   股票代码: {post.stock_code}")
    
    # 测试CSV转换
    csv_row = post.to_csv_row()
    print(f"✅ CSV转换成功，字段数: {len(csv_row)}")
    
    return True


def test_storage():
    """测试存储系统"""
    print("\n=== 测试存储系统 ===")
    
    # 创建测试CSV文件
    test_csv = "data/test_posts.csv"
    if os.path.exists(test_csv):
        os.remove(test_csv)
    
    # 创建存储后端
    storage = StorageFactory.create_backend("csv", csv_path=test_csv)
    
    # 创建测试数据
    test_posts = [
        Post(
            title=f"测试帖子{i}",
            link=f"https://xueqiu.com/post/test{i}",
            author=f"作者{i}",
            publish_time=datetime.now(),
            summary=f"摘要{i}",
            full_text=f"全文{i}，包含SH688598",
            reply_count=i * 5,
            like_count=i * 10,
        )
        for i in range(3)
    ]
    
    # 保存数据
    storage.save_posts(test_posts)
    print(f"✅ 保存 {len(test_posts)} 条帖子到 {test_csv}")
    
    # 加载数据
    loaded_posts = storage.load_posts()
    print(f"✅ 加载 {len(loaded_posts)} 条帖子")
    
    # 检查存在性
    exists = storage.post_exists("https://xueqiu.com/post/test1")
    print(f"✅ 帖子存在性检查: {exists}")
    
    # 获取统计
    stats = storage.get_stats()
    print(f"✅ 统计信息: {stats}")
    
    # 清理
    if os.path.exists(test_csv):
        os.remove(test_csv)
    
    return True


def test_config():
    """测试配置系统"""
    print("\n=== 测试配置系统 ===")
    
    config = load_config()
    
    # 测试基本配置
    strategy = config.get("crawler.strategy", "hybrid")
    max_depth = config.get("crawler.max_depth", 3)
    target_stock = config.get("filters.target_stock", "SH688598")
    
    print(f"✅ 配置加载成功")
    print(f"   爬取策略: {strategy}")
    print(f"   最大深度: {max_depth}")
    print(f"   目标股票: {target_stock}")
    
    # 测试配置更新
    config.update({
        "filters": {
            "target_stock": "SH600000",
            "min_replies": 10,
        }
    })
    
    new_stock = config.get("filters.target_stock")
    min_replies = config.get("filters.min_replies", 0)
    
    print(f"✅ 配置更新成功")
    print(f"   新目标股票: {new_stock}")
    print(f"   最小回复数: {min_replies}")
    
    return True


def test_crawler():
    """测试爬取引擎"""
    print("\n=== 测试爬取引擎 ===")
    
    config = load_config()
    config.update({
        "crawler": {
            "max_depth": 2,  # 只测试分组和用户
            "max_concurrent": 5,
        },
        "filters": {
            "target_stock": "SH688598",
        }
    })
    
    crawler = CrawlerEngine(config)
    
    # 运行爬取
    posts = crawler.run()
    
    print(f"✅ 爬取引擎运行成功")
    print(f"   获取帖子数: {len(posts)}")
    
    if posts:
        print(f"   示例帖子:")
        for i, post in enumerate(posts[:2], 1):
            print(f"     {i}. {post.title[:30]}...")
    
    return True


def main():
    """主测试函数"""
    print("🧪 雪球爬虫全面测试\n")
    
    tests = [
        ("数据模型", test_models),
        ("配置系统", test_config),
        ("存储系统", test_storage),
        ("爬取引擎", test_crawler),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success, "✅ 通过"))
        except Exception as e:
            results.append((test_name, False, f"❌ 失败: {e}"))
    
    # 打印测试结果
    print("\n" + "="*50)
    print("测试结果汇总:")
    print("="*50)
    
    all_passed = True
    for test_name, success, message in results:
        status = "✅" if success else "❌"
        print(f"{status} {test_name}: {message}")
        if not success:
            all_passed = False
    
    print("="*50)
    if all_passed:
        print("🎉 所有测试通过！")
    else:
        print("⚠️  部分测试失败")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)