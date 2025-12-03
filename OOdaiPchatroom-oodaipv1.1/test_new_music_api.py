import requests

def test_new_music_api():
    """测试新的音乐API接口"""
    # 新的音乐API地址
    url = "https://api.qqsuu.cn/api/dm-randmusic"
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0'
    }
    
    # 请求参数
    params = {
        'sort': '热歌榜',
        'format': 'json'
    }
    
    print(f"正在测试新的音乐API: {url}")
    try:
        response = requests.request("GET", url, params=params, headers=headers, timeout=10)
        
        print(f"请求状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n解析后的JSON数据:")
            print(f"状态码: {data.get('code')}")
            print(f"数据: {data.get('data')}")
            
            if data.get("code") == 1:
                music_data = data.get("data", {})
                name = music_data.get("name", "未知歌名")
                url = music_data.get("url", "")
                picurl = music_data.get("picurl", "")
                
                print(f"\n音乐信息:")
                print(f"歌名: {name}")
                print(f"URL: {url}")
                print(f"图片URL: {picurl}")
                
                # 测试URL是否可以访问
                if url:
                    print(f"\n正在测试音乐URL是否可访问...")
                    try:
                        music_response = requests.head(url, timeout=5)
                        print(f"音乐URL状态码: {music_response.status_code}")
                        if music_response.status_code == 200:
                            print("音乐URL可访问，测试成功！")
                        else:
                            print("音乐URL不可访问")
                    except Exception as e:
                        print(f"测试音乐URL时发生异常: {str(e)}")
                
                return True
            else:
                print(f"API返回错误，状态码: {data.get('code')}")
        else:
            print(f"API请求失败，状态码: {response.status_code}")
            
        return False
        
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return False

if __name__ == "__main__":
    test_new_music_api()