try:
    import flask
    import flask_socketio
    import requests
    print("Flask已安装，版本:", flask.__version__)
    print("Flask-SocketIO已安装")
    print("Requests已安装")
    print("所有依赖都已正确安装！")
except ImportError as e:
    print("错误：缺少依赖 -", e)
