# OODaiP聊天室

一个基于Flask和Socket.IO的实时聊天室应用，支持多种特殊命令和功能。

## 功能特性

- 实时聊天功能
- 用户在线状态显示
- 支持多种特殊命令：
  - @成小理：AI对话功能
  - @音乐一下：随机音乐播放
  - @天气：天气查询
  - @新闻：最新新闻获取
  - @电影：电影查询
  - @小视频：小视频功能（开发中）

## 技术栈

- Flask：Web框架
- Flask-SocketIO：实时通信
- Requests：HTTP请求
- Tailwind CSS：前端样式

## 安装和运行

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行应用

```bash
python app.py
```

应用将在 `http://localhost:8000` 启动。

## 项目结构

```
├── app.py              # 主应用文件
├── requirements.txt    # 依赖列表
├── config.json         # 配置文件
├── templates/          # HTML模板
│   ├── login.html      # 登录页面
│   └── chat.html       # 聊天页面
└── static/             # 静态资源
    ├── js/             # JavaScript文件
    │   └── chat.js     # 聊天功能JS
    └── css/            # CSS样式文件
```

## 配置说明

配置文件 `config.json` 包含服务器列表配置：

```json
{
    "servers": [
        {
            "name": "本地服务器",
            "url": "ws://localhost:8000"
        },
        {
            "name": "公网服务器",
            "url": "ws://example.com"
        }
    ]
}
```

## 特殊命令使用

- `@成小理 你好`：与AI助手对话
- `@音乐一下`：获取随机音乐
- `@天气 北京`：查询北京天气
- `@新闻`：获取最新新闻
- `@电影 复仇者联盟`：查询电影信息

## 开发说明

### 添加新命令

在 `app.py` 文件中添加新的命令处理函数，并在 `handle_message` 和 `handle_special_command` 函数中注册。

### 前端开发

前端使用Tailwind CSS进行样式设计，主要逻辑在 `static/js/chat.js` 文件中。

## 许可证

MIT