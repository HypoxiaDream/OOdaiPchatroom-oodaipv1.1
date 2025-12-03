import requests

def test_music_api():
    """使用用户提供的API URL测试音乐API"""
    # 尝试不同的API端点
    urls = [
        "https://xxapi.cn/doc/randomkuwo",
        "https://v2.xxapi.cn/api/randomkuwo"
    ]
    
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0'
    }
    
    for url in urls:
        print(f"\n正在测试API: {url}")
        try:
            response = requests.request("GET", url, headers=headers, timeout=10)
            
            print(f"状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"API返回code: {data.get('code')}")
                print(f"API返回msg: {data.get('msg')}")
                
                if data.get('code') == 200:
                    music_data = data.get('data', {})
                    print("音乐信息:")
                    print(f"  歌名: {music_data.get('name')}")
                    print(f"  歌手: {music_data.get('singer')}")
                    print(f"  音乐URL: {music_data.get('url')}")
                    print(f"  封面URL: {music_data.get('image')}")
                    
                    if music_data.get('url'):
                        print("✓ 成功获取到完整的音乐URL")
                        return True
        except Exception as e:
            print(f"测试失败: {str(e)}")
    
    return False

if __name__ == "__main__":
    success = test_music_api()
    if success:
        print("\n音乐API测试成功！")
    else:
        print("\n音乐API测试失败！")