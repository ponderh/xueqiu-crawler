"""配置管理模块"""
from pathlib import Path
from typing import Any, Dict
from omegaconf import DictConfig, OmegaConf
import hydra
from hydra.core.config_store import ConfigStore

from ..models.post import Post


class CrawlerConfig:
    """爬虫配置类"""
    
    def __init__(self, config_path: str = None):
        if config_path:
            self.config = OmegaConf.load(config_path)
        else:
            # 默认配置
            self.config = OmegaConf.create({
                "crawler": {
                    "strategy": "hybrid",
                    "max_depth": 3,
                    "max_concurrent": 10,
                    "request_timeout": 30,
                },
                "storage": {
                    "backend": "csv",
                    "csv_path": "data/posts.csv",
                    "use_cache": True,
                },
                "filters": {
                    "target_stock": "SH688598",
                    "min_replies": 0,
                    "min_likes": 0,
                }
            })
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        return OmegaConf.select(self.config, key, default=default)
    
    def update(self, updates: Dict[str, Any]) -> None:
        """更新配置"""
        self.config = OmegaConf.merge(self.config, OmegaConf.create(updates))
    
    def save(self, path: str) -> None:
        """保存配置到文件"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        OmegaConf.save(self.config, path)
    
    @property
    def output_fields(self) -> list:
        """输出字段列表"""
        return [
            "title", "link", "author", "publish_time",
            "summary", "full_text", "reply_count", "like_count"
        ]


# 全局配置实例
_config_instance = None


def load_config(config_path: str = None) -> CrawlerConfig:
    """加载配置"""
    global _config_instance
    if _config_instance is None:
        _config_instance = CrawlerConfig(config_path)
    return _config_instance


def get_config() -> CrawlerConfig:
    """获取当前配置"""
    if _config_instance is None:
        return load_config()
    return _config_instance