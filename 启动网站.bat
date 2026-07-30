@echo off
chcp 65001 >nul
title 乐清细纹刻纸 · 本地预览

rem 进入前端工程目录（脚本所在目录下的 yqkz\yqkz-next）
cd /d "%~dp0yqkz\yqkz-next"

rem 首次运行自动安装依赖
if not exist node_modules (
    echo 检测到首次运行，正在安装依赖，请稍候……
    call npm install
    if errorlevel 1 (
        echo.
        echo 依赖安装失败，请检查 Node.js 是否已安装（https://nodejs.org）
        pause
        exit /b 1
    )
)

echo.
echo 正在启动本地预览服务器，浏览器将自动打开……
echo 关闭本窗口或按 Ctrl+C 即可停止服务器。
echo.

rem 延迟 3 秒后自动打开浏览器（等服务器就绪）
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://localhost:5173"

rem 前台启动 dev server（保持窗口打开）
call npm run dev

pause
