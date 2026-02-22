"""模型测试"""
import pytest
from datetime import datetime
from src.xueqiu_crawler.models.post import Post


def test_post_model():
    """测试Post模型"""
    post = Post(
        title="测试标题",
        link="https://xueqiu.com/post/123",
        author="测试作者",
        publish_time="2024-01-01T12:00:00",
        summary="测试摘要",
        full_text="测试全文，包含SH688598",
        reply_count=10,
        like_count=20,
        stock_code="SH688598",
    )
    
    assert post.title == "测试标题"
    assert post.link == "https://xueqiu.com/post/123"
    assert post.author == "测试作者"
    assert isinstance(post.publish_time, datetime)
    assert post.reply_count == 10
    assert post.like_count == 20
    assert post.stock_code == "SH688598"


def test_post_to_csv():
    """测试Post转换为CSV行"""
    post = Post(
        title="测试标题",
        link="https://xueqiu.com/post/123",
        author="测试作者",
        publish_time="2024-01-01T12:00:00",
        summary="测试摘要",
        full_text="测试全文",
        reply_count=10,
        like_count=20,
    )
    
    csv_row = post.to_csv_row()
    
    assert csv_row["title"] == "测试标题"
    assert csv_row["link"] == "https://xueqiu.com/post/123"
    assert csv_row["author"] == "测试作者"
    assert csv_row["reply_count"] == 10
    assert csv_row["like_count"] == 20
    assert len(csv_row) == 8  # 8个标准字段


def test_post_validation():
    """测试Post验证"""
    # 测试无效数据
    with pytest.raises(ValueError):
        Post(
            title="",
            link="",
            author="",
            publish_time="invalid",
            summary="",
            full_text="",
            reply_count=-1,
            like_count=-1,
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])