import requests
import json

# 设置API参数
app_id = "10010469"
key = "ad17af3ed891d867568636d5597d9ca0"

# 测试不同城市的天气查询
cities_to_test = [
    "北京",      # 一线城市
    "上海",      # 一线城市
    "广州",      # 一线城市
    "深圳",      # 一线城市
    "南京",      # 原支持的城市
    "合肥",      # 新支持的城市 - 安徽省会
    "福州",      # 新支持的城市 - 福建省会
    "南昌",      # 新支持的城市 - 江西省会
    "济南",      # 新支持的城市 - 山东省会
    "郑州",      # 新支持的城市 - 河南省会
    "长沙",      # 新支持的城市 - 湖南省会
    "海口",      # 新支持的城市 - 海南省省会
    "贵阳",      # 新支持的城市 - 贵州省省会
    "昆明",      # 新支持的城市 - 云南省省会
    "拉萨",      # 新支持的城市 - 西藏自治区首府
    "西宁",      # 新支持的城市 - 青海省省会
    "银川",      # 新支持的城市 - 宁夏回族自治区首府
    "乌鲁木齐",   # 新支持的城市 - 新疆维吾尔自治区首府
    "呼和浩特",   # 新支持的城市 - 内蒙古自治区首府
    "沈阳",      # 新支持的城市 - 辽宁省省会
    "长春",      # 新支持的城市 - 吉林省省会
    "哈尔滨",     # 新支持的城市 - 黑龙江省会
    "苏州",      # 新支持的城市 - 江苏省地级市
    "厦门",      # 新支持的城市 - 福建省地级市
    "青岛",      # 新支持的城市 - 山东省地级市
    "大连",      # 新支持的城市 - 辽宁省地级市
    "三亚",      # 新支持的城市 - 海南省地级市
    "桂林",      # 新支持的城市 - 广西壮族自治区地级市
    "丽江",      # 新支持的城市 - 云南省地级市
    "敦煌",      # 新支持的城市 - 甘肃省县级市
    "义乌"       # 新支持的城市 - 浙江省县级市
]

print("测试天气API对全国城市的支持情况：")
print("=" * 70)

# 测试前15个城市
successful_cities = []
failed_cities = []

for city in cities_to_test[:15]:  # 测试前15个城市以避免请求过多
    try:
        url = f"https://cn.apihz.cn/api/tianqi/tqyb.php?id={app_id}&key={key}&place={city}"
        response = requests.get(url)
        response.raise_for_status()  # 检查网络请求是否成功
        
        data = response.json()
        
        if data.get('code') == 200:
            # API调用成功，解析天气数据
            city_name = data.get('name', city)
            temperature = data.get('nowinfo', {}).get('temperature', '未知')
            
            successful_cities.append((city, city_name, temperature))
            print(f"✓ {city} → {city_name}: 温度 {temperature}°C")
        else:
            # API返回错误
            failed_cities.append((city, data.get('msg', '未知错误')))
            print(f"✗ {city}: API错误 - {data.get('msg', '未知错误')}")
            
    except Exception as e:
        # 请求失败
        failed_cities.append((city, str(e)))
        print(f"✗ {city}: 请求失败 - {str(e)}")

print("=" * 70)
print(f"测试结果：成功 {len(successful_cities)} 个，失败 {len(failed_cities)} 个")

if successful_cities:
    print("\n成功查询的城市：")
    for city, name, temp in successful_cities[:5]:  # 只显示前5个成功的
        print(f"  - {city} → {name}: {temp}°C")
    if len(successful_cities) > 5:
        print(f"  ... 以及 {len(successful_cities) - 5} 个更多城市")

if failed_cities:
    print("\n查询失败的城市：")
    for city, error in failed_cities[:3]:  # 只显示前3个失败的
        print(f"  - {city}: {error}")
    if len(failed_cities) > 3:
        print(f"  ... 以及 {len(failed_cities) - 3} 个更多城市")

print("\n测试完成！")