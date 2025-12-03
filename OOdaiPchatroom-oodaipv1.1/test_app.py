import requests

# 测试应用程序是否正常运行
try:
    response = requests.get('http://localhost:5000/config.json')
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        print(f"配置数据: {response.json()}")
        print("应用程序运行正常!")
    else:
        print("应用程序响应异常")
except Exception as e:
    print(f"连接失败: {e}")

# 测试@新闻功能
try:
    from app import handle_news_command
    news_html = handle_news_command("测试用户")
    print("\n@新闻功能测试:")
    print(f"生成的HTML长度: {len(news_html)} 字符")
    print("@新闻功能正常工作!")
except Exception as e:
    print(f"\n@新闻功能测试失败: {e}")
    import traceback
    traceback.print_exc()