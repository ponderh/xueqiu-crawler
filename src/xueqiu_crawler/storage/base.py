"""存储后端抽象类"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pathlib import Path
import json
from ..models.post import Post


class StorageBackend(ABC):
    """存储后端抽象类"""
    
    @abstractmethod
    def save_posts(self, posts: List[Post]) -> None:
        """保存帖子数据"""
        pass
    
    @abstractmethod
    def load_posts(self, filters: Optional[Dict[str, Any]] = None) -> List[Post]:
        """加载帖子数据"""
        pass
    
    @abstractmethod
    def post_exists(self, link: str) -> bool:
        """检查帖子是否已存在"""
        pass
    
    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        pass


class StorageFactory:
    """存储工厂"""
    
    @staticmethod
    def create_backend(backend_type: str = "csv", **kwargs) -> StorageBackend:
        """创建存储后端"""
        if backend_type == "csv":
            from .csv_store import CSVStore
            return CSVStore(**kwargs)
        elif backend_type == "sqlite":
            from .sqlite_store import SQLiteStore
            return SQLiteStore(**kwargs)
        else:
            raise ValueError(f"不支持的存储后端类型: {backend_type}")