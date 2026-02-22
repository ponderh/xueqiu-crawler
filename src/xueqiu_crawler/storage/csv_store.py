"""CSV存储后端"""
import csv
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
from loguru import logger
from ..models.post import Post
from .base import StorageBackend


class CSVStore(StorageBackend):
    """CSV存储后端"""
    
    def __init__(self, csv_path: str = "data/posts.csv"):
        self.csv_path = Path(csv_path)
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 8个标准字段
        self.fieldnames = [
            "title", "link", "author", "publish_time",
            "summary", "full_text", "reply_count", "like_count"
        ]
        
        logger.info(f"CSV存储初始化: {self.csv_path}")
    
    def save_posts(self, posts: List[Post]) -> None:
        """保存帖子数据到CSV"""
        if not posts:
            logger.warning("没有帖子数据需要保存")
            return
        
        # 转换为CSV行
        rows = [post.to_csv_row() for post in posts]
        
        file_exists = self.csv_path.exists()
        
        try:
            with open(self.csv_path, "a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.fieldnames)
                if not file_exists:
                    writer.writeheader()
                writer.writerows(rows)
            
            logger.info(f"成功保存 {len(posts)} 条帖子到 {self.csv_path}")
        except Exception as e:
            logger.error(f"保存CSV失败: {e}")
            raise
    
    def load_posts(self, filters: Optional[Dict[str, Any]] = None) -> List[Post]:
        """从CSV加载帖子数据"""
        if not self.csv_path.exists():
            logger.warning(f"CSV文件不存在: {self.csv_path}")
            return []
        
        try:
            # 使用pandas加载，性能更好
            df = pd.read_csv(self.csv_path)
            
            # 应用过滤器
            if filters:
                for key, value in filters.items():
                    if key in df.columns:
                        if isinstance(value, (list, tuple)):
                            df = df[df[key].isin(value)]
                        else:
                            df = df[df[key] == value]
            
            # 转换为Post对象
            posts = []
            for _, row in df.iterrows():
                try:
                    post = Post(
                        title=str(row.get('title', '')),
                        link=str(row.get('link', '')),
                        author=str(row.get('author', '')),
                        publish_time=row.get('publish_time'),
                        summary=str(row.get('summary', '')),
                        full_text=str(row.get('full_text', '')),
                        reply_count=int(row.get('reply_count', 0)),
                        like_count=int(row.get('like_count', 0)),
                    )
                    posts.append(post)
                except Exception as e:
                    logger.warning(f"解析CSV行失败: {e}")
            
            logger.info(f"从CSV加载 {len(posts)} 条帖子")
            return posts
            
        except Exception as e:
            logger.error(f"加载CSV失败: {e}")
            return []
    
    def post_exists(self, link: str) -> bool:
        """检查帖子是否已存在"""
        if not self.csv_path.exists():
            return False
        
        try:
            df = pd.read_csv(self.csv_path)
            return link in df['link'].values
        except Exception as e:
            logger.error(f"检查帖子存在性失败: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        if not self.csv_path.exists():
            return {"total_posts": 0, "file_size": 0}
        
        try:
            df = pd.read_csv(self.csv_path)
            file_size = self.csv_path.stat().st_size
            
            return {
                "total_posts": len(df),
                "unique_authors": df['author'].nunique(),
                "file_size_bytes": file_size,
                "file_size_mb": file_size / 1024 / 1024,
            }
        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
            return {"total_posts": 0, "file_size": 0}