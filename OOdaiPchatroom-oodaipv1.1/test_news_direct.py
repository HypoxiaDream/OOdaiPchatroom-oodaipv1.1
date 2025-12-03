#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
直接测试新闻功能的脚本，绕过Web服务器启动问题
"""

import requests

def handle_news_command(nickname):
    try:
        # 新闻API地址
        url = "https://api.yujn.cn/api/new.php"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # 请求参数
        params = {
            'count': 10
        }
        
        print(f"[INFO] 正在调用新闻API: {url}")
        response = requests.request("GET", url, params=params, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"[ERROR] 新闻API请求失败，状态码: {response.status_code}")
            return f"{nickname} 新闻查询失败，请稍后重试"
            
        data = response.json()
        
        if data.get("code") != 200:
            print(f"[ERROR] 新闻API返回错误: {data.get('message', '未知错误')}")
            return f"{nickname} 新闻查询失败，请稍后重试"
            
        news_list = data.get("data", [])
        
        if not news_list:
            return f"{nickname} 暂时没有最新新闻"
        
        # 构建新闻卡片HTML
        news_cards = ""
        
        # 只显示前5条新闻
        for news in news_list[:5]:
            title = news.get("title", "未知标题")
            brief = news.get("brief", "暂无摘要")
            time = news.get("time", "")
            image = news.get("image", "")
            url = news.get("url", "#")
            
            # 处理图片URL（移除可能的额外引号）
            if image:
                image = image.strip().strip("'\"`")
            else:
                image = "https://via.placeholder.com/300x160?text=News"
            
            # 处理URL（移除可能的额外引号）
            if url:
                url = url.strip().strip("'\"`")
            
            news_card = f"""
            <div class="news-card bg-card rounded-xl p-4 border border-gray-800 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
                <a href="{url}" target="_blank" rel="noopener noreferrer" class="block">
                    <div class="flex flex-col lg:flex-row space-y-4 lg:space-y-0 lg:space-x-4">
                        <div class="lg:w-1/3">
                            <img src="{image}" alt="{title}" class="w-full h-40 object-cover rounded-lg shadow-md">
                        </div>
                        <div class="lg:w-2/3">
                            <div class="flex items-center mb-2">
                                <span class="text-xs text-muted mr-2">{time}</span>
                                <span class="text-xs bg-accent text-white px-2 py-0.5 rounded-full">新闻</span>
                            </div>
                            <h3 class="text-white font-semibold text-lg mb-2 line-clamp-2 hover:text-accent transition-colors">{title}</h3>
                            <p class="text-gray-400 text-sm line-clamp-3">{brief}</p>
                        </div>
                    </div>
                </a>
            </div>
            """
            
            news_cards += news_card
        
        # 添加提示信息
        note_html = '<p class="text-gray-500 text-xs mt-4 text-center">📢 点击卡片查看完整新闻内容</p>'
        
        return news_cards + note_html
        
    except Exception as e:
        print(f"[ERROR] 新闻查询异常: {str(e)}")
        return f"{nickname} 新闻查询失败，请稍后重试"

# 直接测试函数
if __name__ == "__main__":
    print("测试新闻功能...")
    result = handle_news_command("测试用户")
    print("\n结果:")
    print(result)
    print("\n测试完成！")
