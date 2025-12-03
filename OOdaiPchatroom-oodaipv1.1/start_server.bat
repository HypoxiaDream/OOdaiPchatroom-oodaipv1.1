@echo off
REM 直接使用Python运行，不激活虚拟环境
python -m pip install -r requirements.txt

REM 运行应用程序
python app.py

REM 暂停以便查看输出
pause