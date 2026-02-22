"""工具函数模块"""
import asyncio
import time
from datetime import datetime
from typing import Any, Callable, Optional
from functools import wraps
from loguru import logger
import json
from pathlib import Path


def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None):
    """设置日志"""
    import sys
    
    # 移除默认处理器
    logger.remove()
    
    # 控制台输出
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=log_level,
        colorize=True,
    )
    
    # 文件输出
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.add(
            log_path,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=log_level,
            rotation="10 MB",
            retention="30 days",
            compression="zip",
        )
    
    return logger


def timer(func: Callable) -> Callable:
    """计时装饰器"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        logger.debug(f"函数 {func.__name__} 执行时间: {end_time - start_time:.2f}秒")
        return result
    return wrapper


def async_timer(func: Callable) -> Callable:
    """异步计时装饰器"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        logger.debug(f"异步函数 {func.__name__} 执行时间: {end_time - start_time:.2f}秒")
        return result
    return wrapper


def load_cookies(cookie_file: str) -> dict:
    """加载Cookie文件"""
    cookie_path = Path(cookie_file)
    if not cookie_path.exists():
        logger.warning(f"Cookie文件不存在: {cookie_file}")
        return {}
    
    try:
        with open(cookie_path, 'r', encoding='utf-8') as f:
            cookies = json.load(f)
        logger.info(f"成功加载 {len(cookies)} 个Cookie")
        return cookies
    except Exception as e:
        logger.error(f"加载Cookie失败: {e}")
        return {}


def save_cookies(cookies: dict, cookie_file: str):
    """保存Cookie文件"""
    cookie_path = Path(cookie_file)
    cookie_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(cookie_path, 'w', encoding='utf-8') as f:
            json.dump(cookies, f, ensure_ascii=False, indent=2)
        logger.info(f"成功保存Cookie到: {cookie_file}")
    except Exception as e:
        logger.error(f"保存Cookie失败: {e}")


def format_size(size_bytes: int) -> str:
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def parse_xueqiu_time(time_str: str) -> Optional[datetime]:
    """解析雪球时间格式"""
    try:
        # 尝试常见格式
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%S.%f",
            "%Y-%m-%dT%H:%M:%S.%fZ",
            "%Y年%m月%d日 %H:%M",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except ValueError:
                continue
        
        logger.warning(f"无法解析时间格式: {time_str}")
        return None
    except Exception as e:
        logger.error(f"解析时间失败: {e}")
        return None


def filter_by_stock(text: str, stock_codes: list) -> bool:
    """检查文本是否包含指定股票代码"""
    if not stock_codes:
        return True
    
    text_lower = text.lower()
    for stock in stock_codes:
        if stock.lower() in text_lower:
            return True
    
    return False


async def run_async(func: Callable, *args, **kwargs) -> Any:
    """运行异步函数"""
    try:
        return await func(*args, **kwargs)
    except asyncio.CancelledError:
        raise
    except Exception as e:
        logger.error(f"异步函数执行失败: {e}")
        raise