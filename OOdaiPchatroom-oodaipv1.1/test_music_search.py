import requests

def test_music_search():
    """测试音乐搜索功能"""
    # 尝试不同的API端点和参数
    search_url = "https://v2.xxapi.cn/api/kuwo/search"
    
    # 搜索参数
    params = {
        'keyword': '晴天',  # 要搜索的歌曲名
        'limit': 5
    }
    
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0'
    }
    
    print(f"正在测试音乐搜索API: {search_url}")
    try:
        # 尝试GET请求
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        
        print(f"GET请求状态码: {response.status_code}")
        print(f"GET响应内容: {response.text}")
        
        # 如果GET请求失败，尝试POST请求
        if response.status_code != 200:
            print("\n尝试POST请求...")
            response = requests.post(search_url, data=params, headers=headers, timeout=10)
            print(f"POST请求状态码: {response.status_code}")
            print(f"POST响应内容: {response.text}")
            
        return True
        
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return False

def test_random_music():
    """测试随机音乐API"""
    url = "https://v2.xxapi.cn/api/randomkuwo"
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0'
    }
    
    print(f"\n正在测试随机音乐API: {url}")
    try:
        response = requests.get(url, headers=headers, timeout=10)
        
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"音乐信息: {data.get('data', {})}")
            return True
    except Exception as e:
        print(f"测试失败: {str(e)}")
    
    return False

if __name__ == "__main__":
    test_music_search()
    test_random_music()