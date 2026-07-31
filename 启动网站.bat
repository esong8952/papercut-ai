@echo off
chcp 65001 >nul
title 乐清细纹刻纸 · 本地预览

rem 进入前端工程目录（脚本所在目录下的 yqkz\yqkz-next）
cd /d "%~dp0yqkz\yqkz-next"

rem 检查 Node.js 环境
where node >nul 2>nul
if errorlevel 1 (
    echo 未检测到 Node.js，请先安装：https://nodejs.org
    pause
    exit /b 1
)

rem 端口 5173 已被占用：说明服务器已在运行，直接打开浏览器即可
netstat -ano | findstr ":5173 " | findstr "LISTENING" >nul 2>nul
if not errorlevel 1 (
    echo 检测到服务器已在运行，直接打开浏览器……
    start http://localhost:5173
    exit /b 0
)

rem 首次运行自动安装依赖
if not exist node_modules (
    echo 检测到首次运行，正在安装依赖，请稍候……
    call npm install
    if errorlevel 1 (
        echo.
        echo 依赖安装失败，请检查网络连接后重试
        pause
        exit /b 1
    )
)

echo.
echo 正在启动本地预览服务器，浏览器将自动打开……
echo 关闭本窗口或按 Ctrl+C 即可停止服务器。
echo.
echo 【扫码演示】手机扫码需要同一 WiFi，并用下方 Network 局域网地址打开网站。
echo.

rem 延迟 3 秒后自动打开浏览器（等服务器就绪）
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://localhost:5173"

rem 前台启动 dev server（固定 5173 端口；--host 开放局域网，供评委手机扫码访问）
call npx vite --port 5173 --strictPort --host

pause
