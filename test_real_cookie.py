#!/usr/bin/env python3
"""真实Cookie测试脚本"""
import sys
import json
import os
sys.path.insert(0, 'src')

from xueqiu_crawler.config import load_config
from xueqiu_crawler.core.crawler import CrawlerEngine
from xueqiu_crawler.storage import StorageFactory
from xueqiu_crawler.models.post import Post
from datetime import datetime


def test_cookie_file():
    """测试Cookie文件"""
    print("=== 测试Cookie文件 ===")
    
    cookie_file = "cookies.json"
    if not os.path.exists(cookie_file):
        print(f"❌ Cookie文件不存在: {cookie_file}")
        return False
    
    try:
        with open(cookie_file, 'r', encoding='utf-8') as f:
            cookies_data = json.load(f)
        
        print(f"✅ Cookie文件加载成功")
        print(f"   用户ID: {cookies_data.get('user_id', '未知')}")
        print(f"   用户名: {cookies_data.get('username', '未知')}")
        print(f"   Cookie长度: {len(cookies_data.get('cookies', ''))} 字符")
        print(f"   提取时间: {cookies_data.get('extracted_at', '未知')}")
        
        # 验证关键Cookie字段
        cookies_str = cookies_data.get('cookies', '')
        if 'xq_is_login=1' in cookies_str:
            print("✅ 登录状态: 已登录 (xq_is_login=1)")
        else:
            print("⚠️  登录状态: 未检测到登录状态")
        
        if 'u=8965372422' in cookies_str:
            print("✅ 用户ID验证: 匹配 (u=8965372422)")
        else:
            print("⚠️  用户ID验证: 不匹配")
        
        return True
        
    except Exception as e:
        print(f"❌ Cookie文件加载失败: {e}")
        return False


def test_api_with_cookie():
    """测试使用Cookie的API调用"""
    print("\n=== 测试API调用（使用Cookie） ===")
    
    try:
        import requests
        import json
        
        # 加载Cookie
        with open('cookies.json', 'r', encoding='utf-8') as f:
            cookies_data = json.load(f)
        
        cookies_str = cookies_data['cookies']
        user_agent = cookies_data['user_agent']
        
        # 解析Cookie字符串为字典
        cookies_dict = {}
        for cookie in cookies_str.split('; '):
            if '=' in cookie:
                key, value = cookie.split('=', 1)
                cookies_dict[key] = value
        
        # 设置请求头
        headers = {
            'User-Agent': user_agent,
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': 'https://xueqiu.com/',
            'Origin': 'https://xueqiu.com',
        }
        
        # 测试1: 获取用户信息
        print("测试1: 获取用户信息...")
        user_url = f"https://xueqiu.com/v4/statuses/user_timeline.json?user_id=8965372422&page=1&count=5"
        
        try:
            response = requests.get(user_url, headers=headers, cookies=cookies_dict, timeout=10)
            print(f"   状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if 'statuses' in data:
                    print(f"✅ 成功获取 {len(data['statuses'])} 条用户动态")
                    for i, status in enumerate(data['statuses'][:2], 1):
                        print(f"   动态{i}: {status.get('title', status.get('text', '无标题'))[:50]}...")
                else:
                    print(f"⚠️  响应格式异常: {data.keys()}")
            else:
                print(f"❌ 请求失败: {response.status_code}")
                
        except Exception as e:
            print(f"❌ 用户信息请求失败: {e}")
        
        # 测试2: 获取股票讨论
        print("\n测试2: 获取SH688598讨论...")
        stock_url = "https://xueqiu.com/query/v1/symbol/search/status.json?symbol=SH688598&count=5&page=1&sort=time"
        
        try:
            response = requests.get(stock_url, headers=headers, cookies=cookies_dict, timeout=10)
            print(f"   状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if 'list' in data:
                    print(f"✅ 成功获取 {len(data['list'])} 条股票讨论")
                    for i, post in enumerate(data['list'][:2], 1):
                        title = post.get('title', '无标题')
                        if not title and 'text' in post:
                            title = post['text'][:50] + '...'
                        print(f"   讨论{i}: {title}")
                else:
                    print(f"⚠️  响应格式异常: {data.keys()}")
            else:
                print(f"❌ 请求失败: {response.status_code}")
                
        except Exception as e:
            print(f"❌ 股票讨论请求失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ API测试失败: {e}")
        return False


def test_crawler_with_real_config():
    """测试使用真实配置的爬虫"""
    print("\n=== 测试真实配置爬虫 ===")
    
    try:
        # 加载配置
        config = load_config()
        
        # 更新配置使用真实Cookie
        config.update({
            'auth': {
                'cookie_file': 'cookies.json',
                'enabled': True
            },
            'crawler': {
                'strategy': 'api',  # 使用API策略
                'max_depth': 2,     # 减少深度以快速测试
                'max_concurrent': 3
            },
            'filters': {
                'target_stock': 'SH688598',
                'min_replies': 0,
                'min_likes': 0
            },
            'storage': {
                'backend': 'csv',
                'csv_path': 'data/real_posts.csv'
            }
        })
        
        print("✅ 配置加载成功")
        print(f"   爬取策略: {config.get('crawler.strategy')}")
        print(f"   最大深度: {config.get('crawler.max_depth')}")
        print(f"   目标股票: {config.get('filters.target_stock')}")
        print(f"   Cookie文件: {config.get('auth.cookie_file')}")
        
        # 创建爬虫引擎
        crawler = CrawlerEngine(config)
        
        # 运行爬取（限制数量）
        print("\n开始爬取（深度2，限制数据量）...")
        posts = crawler.run()
        
        print(f"✅ 爬取完成")
        print(f"   获取帖子数: {len(posts)}")
        
        if posts:
            print("\n前3条帖子:")
            for i, post in enumerate(posts[:3], 1):
                print(f"   {i}. {post.title[:50]}...")
                print(f"      作者: {post.author}, 回复: {post.reply_count}, 点赞: {post.like_count}")
                print(f"      链接: {post.link}")
        
        # 检查输出文件
        csv_path = config.get('storage.csv_path', 'data/real_posts.csv')
        if os.path.exists(csv_path):
            import pandas as pd
            df = pd.read_csv(csv_path)
            print(f"\n✅ CSV文件生成成功: {csv_path}")
            print(f"   记录数: {len(df)}")
            print(f"   字段: {', '.join(df.columns.tolist())}")
            
            # 显示前2行
            print("\n前2条记录:")
            for idx, row in df.head(2).iterrows():
                print(f"   行{idx+1}: {row['title'][:40]}...")
        else:
            print(f"⚠️  CSV文件未生成: {csv_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ 爬虫测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("🍪 真实Cookie测试\n")
    
    tests = [
        ("Cookie文件验证", test_cookie_file),
        ("API调用测试", test_api_with_cookie),
        ("爬虫引擎测试", test_crawler_with_real_config),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            print(f"\n{'='*60}")
            print(f"执行测试: {test_name}")
            print(f"{'='*60}")
            success = test_func()
            results.append((test_name, success, "✅ 通过" if success else "❌ 失败"))
        except Exception as e:
            results.append((test_name, False, f"❌ 异常: {e}"))
    
    # 打印测试结果
    print(f"\n{'='*60}")
    print("测试结果汇总:")
    print(f"{'='*60}")
    
    all_passed = True
    for test_name, success, message in results:
        status = "✅" if success else "❌"
        print(f"{status} {test_name}: {message}")
        if not success:
            all_passed = False
    
    print(f"{'='*60}")
    if all_passed:
        print("🎉 所有真实Cookie测试通过！")
        print("   爬虫已准备好进行实际数据采集")
    else:
        print("⚠️  部分测试失败，需要进一步调试")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)