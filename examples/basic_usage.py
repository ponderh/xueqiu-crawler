"""基本使用示例"""
import asyncio
import sys
sys.path.insert(0, 'src')
from xueqiu_crawler.core.crawler import CrawlerEngine
from xueqiu_crawler.config import load_config


def example_sync():
    """同步使用示例"""
    print("=== 同步使用示例 ===")
    
    # 创建配置
    config = load_config()
    
    # 更新配置
    config.update({
        "filters": {
            "target_stock": "SH688598",
        },
        "crawler": {
            "max_depth": 2,  # 只爬取分组和用户
        }
    })
    
    # 创建爬取引擎
    crawler = CrawlerEngine(config)
    
    # 运行爬取
    posts = crawler.run()
    
    print(f"爬取到 {len(posts)} 条帖子")
    
    if posts:
        print("\n前3条帖子:")
        for i, post in enumerate(posts[:3], 1):
            print(f"{i}. {post.title}")
            print(f"   作者: {post.author}, 回复: {post.reply_count}, 点赞: {post.like_count}")
            print()


async def example_async():
    """异步使用示例"""
    print("=== 异步使用示例 ===")
    
    from xueqiu_crawler.core.crawler import APICrawler
    
    # 创建API爬取器
    crawler = APICrawler()
    
    # 爬取分组
    groups = await crawler.crawl_groups()
    print(f"爬取到 {len(groups)} 个分组:")
    for group in groups:
        print(f"  - {group['name']} ({group['member_count']} 成员)")
    
    # 爬取第一个分组的用户
    if groups:
        users = await crawler.crawl_users(groups[0])
        print(f"\n分组 '{groups[0]['name']}' 有 {len(users)} 个用户:")
        for user in users:
            print(f"  - {user['username']} ({user['posts_count']} 帖子)")


def example_storage():
    """存储使用示例"""
    print("=== 存储使用示例 ===")
    
    from xueqiu_crawler.storage import StorageFactory
    
    # 创建CSV存储
    csv_store = StorageFactory.create_backend("csv", csv_path="example_posts.csv")
    
    # 创建一些测试数据
    from xueqiu_crawler.models.post import Post
    from datetime import datetime
    
    test_posts = [
        Post(
            title="测试帖子1",
            link="https://xueqiu.com/post/1",
            author="作者1",
            publish_time=datetime.now(),
            summary="摘要1",
            full_text="全文1，包含SH688598",
            reply_count=10,
            like_count=20,
        ),
        Post(
            title="测试帖子2",
            link="https://xueqiu.com/post/2",
            author="作者2",
            publish_time=datetime.now(),
            summary="摘要2",
            full_text="全文2",
            reply_count=5,
            like_count=15,
        ),
    ]
    
    # 保存数据
    csv_store.save_posts(test_posts)
    print(f"保存了 {len(test_posts)} 条帖子到 example_posts.csv")
    
    # 加载数据
    loaded_posts = csv_store.load_posts()
    print(f"从CSV加载了 {len(loaded_posts)} 条帖子")
    
    # 获取统计信息
    stats = csv_store.get_stats()
    print(f"统计信息: {stats}")


def main():
    """主函数"""
    print("雪球爬虫使用示例\n")
    
    # 同步示例
    example_sync()
    
    # 存储示例
    example_storage()
    
    # 异步示例
    asyncio.run(example_async())
    
    print("\n示例完成！")


if __name__ == "__main__":
    main()