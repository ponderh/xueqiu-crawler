"""帖子数据模型"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, validator


class Post(BaseModel):
    """帖子数据模型 - 8个标准字段"""
    title: str = Field(..., description="帖子标题")
    link: str = Field(..., description="帖子链接")
    author: str = Field(..., description="作者")
    publish_time: datetime = Field(..., description="发布时间")
    summary: str = Field(..., description="摘要")
    full_text: str = Field(..., description="全文")
    reply_count: int = Field(default=0, description="回复数")
    like_count: int = Field(default=0, description="点赞数")
    
    # 扩展字段（可选）
    stock_code: Optional[str] = Field(None, description="相关股票代码")
    group_name: Optional[str] = Field(None, description="所属分组")
    
    @validator('publish_time', pre=True)
    def parse_publish_time(cls, v):
        """解析发布时间"""
        if isinstance(v, str):
            # 尝试解析雪球时间格式
            try:
                return datetime.fromisoformat(v.replace('Z', '+00:00'))
            except ValueError:
                # 其他格式的解析
                pass
        return v
    
    def to_csv_row(self) -> dict:
        """转换为CSV行"""
        return {
            "title": self.title,
            "link": self.link,
            "author": self.author,
            "publish_time": self.publish_time.isoformat(),
            "summary": self.summary,
            "full_text": self.full_text,
            "reply_count": self.reply_count,
            "like_count": self.like_count,
        }


class User(BaseModel):
    """用户模型"""
    user_id: str
    username: str
    followers: int = 0
    following: int = 0
    posts_count: int = 0
    
    
class Group(BaseModel):
    """分组模型"""
    group_id: str
    name: str
    member_count: int = 0
    post_count: int = 0