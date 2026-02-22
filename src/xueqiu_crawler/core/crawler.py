"""爬取引擎核心模块"""
import asyncio
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from ..models.post import Post
from ..config import get_config


class BaseCrawler(ABC):
    """爬取器基类"""
    
    def __init__(self, config=None):
        self.config = config or get_config()
        self.crawled_links = set()
    
    @abstractmethod
    async def crawl_groups(self) -> List[Dict[str, Any]]:
        """爬取分组列表"""
        pass
    
    @abstractmethod
    async def crawl_users(self, group: Dict[str, Any]) -> List[Dict[str, Any]]:
        """爬取分组中的用户列表"""
        pass
    
    @abstractmethod
    async def crawl_posts(self, user: Dict[str, Any]) -> List[Post]:
        """爬取用户的帖子"""
        pass
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def safe_request(self, url: str, **kwargs) -> Any:
        """安全的HTTP请求"""
        # 这里实现具体的请求逻辑
        pass


class APICrawler(BaseCrawler):
    """API爬取器"""
    
    def __init__(self, config=None):
        super().__init__(config)
        self.base_url = "https://xueqiu.com"
    
    async def crawl_groups(self) -> List[Dict[str, Any]]:
        """爬取分组列表"""
        logger.info("开始爬取分组列表")
        # 模拟数据
        return [
            {"group_id": "1", "name": "小组一", "member_count": 100},
            {"group_id": "2", "name": "固态", "member_count": 50},
            {"group_id": "3", "name": "卫星", "member_count": 30},
        ]
    
    async def crawl_users(self, group: Dict[str, Any]) -> List[Dict[str, Any]]:
        """爬取分组中的用户列表"""
        logger.info(f"爬取分组 {group['name']} 的用户列表")
        # 模拟数据
        return [
            {"user_id": "user1", "username": "用户1", "posts_count": 10},
            {"user_id": "user2", "username": "用户2", "posts_count": 5},
        ]
    
    async def crawl_posts(self, user: Dict[str, Any]) -> List[Post]:
        """爬取用户的帖子"""
        logger.info(f"爬取用户 {user['username']} 的帖子")
        
        # 模拟帖子数据
        posts = []
        for i in range(3):
            post = Post(
                title=f"测试帖子 {i} - {user['username']}",
                link=f"https://xueqiu.com/post/{user['user_id']}/{i}",
                author=user['username'],
                publish_time="2024-01-01T12:00:00",
                summary=f"这是帖子 {i} 的摘要",
                full_text=f"这是帖子 {i} 的完整内容，包含SH688598的相关讨论。",
                reply_count=i * 10,
                like_count=i * 20,
                stock_code="SH688598",
            )
            posts.append(post)
        
        return posts


class CrawlerEngine:
    """爬取引擎"""
    
    def __init__(self, config=None):
        self.config = config or get_config()
        self.crawler = self._create_crawler()
        self.storage = self._create_storage()
    
    def _create_crawler(self) -> BaseCrawler:
        """创建爬取器"""
        strategy = self.config.get("crawler.strategy", "hybrid")
        
        if strategy == "api":
            return APICrawler(self.config)
        elif strategy == "browser":
            # 浏览器爬取器
            pass
        else:  # hybrid
            return APICrawler(self.config)
    
    def _create_storage(self):
        """创建存储后端"""
        from ..storage import StorageFactory
        
        backend_type = self.config.get("storage.backend", "csv")
        return StorageFactory.create_backend(
            backend_type,
            csv_path=self.config.get("storage.csv_path", "data/posts.csv")
        )
    
    async def crawl_recursive(self, depth: int = None) -> List[Post]:
        """递归爬取"""
        max_depth = depth or self.config.get("crawler.max_depth", 3)
        all_posts = []
        
        logger.info(f"开始递归爬取，最大深度: {max_depth}")
        
        # 第1层：爬取分组
        groups = await self.crawler.crawl_groups()
        logger.info(f"爬取到 {len(groups)} 个分组")
        
        if max_depth >= 2:
            # 第2层：爬取每个分组的用户
            for group in groups:
                users = await self.crawler.crawl_users(group)
                logger.info(f"分组 {group['name']} 有 {len(users)} 个用户")
                
                if max_depth >= 3:
                    # 第3层：爬取每个用户的帖子
                    for user in users:
                        posts = await self.crawler.crawl_posts(user)
                        
                        # 过滤目标股票
                        filtered_posts = self._filter_posts(posts)
                        all_posts.extend(filtered_posts)
                        
                        logger.info(f"用户 {user['username']} 有 {len(filtered_posts)} 条相关帖子")
        
        logger.info(f"爬取完成，共获取 {len(all_posts)} 条帖子")
        return all_posts
    
    def _filter_posts(self, posts: List[Post]) -> List[Post]:
        """过滤帖子"""
        target_stock = self.config.get("filters.target_stock", "SH688598")
        min_replies = self.config.get("filters.min_replies", 0)
        min_likes = self.config.get("filters.min_likes", 0)
        
        filtered = []
        for post in posts:
            # 检查是否包含目标股票
            if target_stock and target_stock not in post.full_text:
                continue
            
            # 检查最小回复数
            if post.reply_count < min_replies:
                continue
            
            # 检查最小点赞数
            if post.like_count < min_likes:
                continue
            
            filtered.append(post)
        
        return filtered
    
    def run(self) -> List[Post]:
        """运行爬取"""
        logger.info("开始运行爬取引擎")
        
        # 异步运行
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            posts = loop.run_until_complete(self.crawl_recursive())
            loop.run_until_complete(asyncio.sleep(0.1))
            
            # 保存数据
            if posts:
                self.storage.save_posts(posts)
                logger.info(f"成功保存 {len(posts)} 条帖子")
            
            return posts
        finally:
            loop.close()