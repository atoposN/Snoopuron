@echo off
chcp 65001 >nul
title Snoopuron Windows Installer Builder (.exe)
echo ============================================================================
echo   Snoopuron v5.7 — Windows Standalone Installer ^& Portable .exe Builder
echo ============================================================================
echo.

where node >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] 未检测到 Node.js！请先前往 https://nodejs.org 下载安装 LTS 版本（勾选默认选项），重新打开本脚本即可。
    pause
    exit /b 1
)

echo [1/3] Node.js 已就绪:
node -v
call npm -v
echo.

REM Disable automatic code-signing certificate lookup for local unsigned builds
set CSC_IDENTITY_AUTO_DISCOVERY=false
REM Speed up Electron binary download in mainland China / Asia networks if needed
if "%ELECTRON_MIRROR%"=="" (
    set ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/
    set ELECTRON_BUILDER_BINARIES_MIRROR=https://npmmirror.com/mirrors/electron-builder-binaries/
)

echo [2/3] 正在安装 Electron 打包依赖 (首次运行约需 1-3 分钟)...
call npm install
if %ERRORLEVEL% neq 0 (
    echo [WARN] 默认源下载失败，尝试切换 npmmirror 镜像重试...
    call npm install --registry=https://registry.npmmirror.com
    if %ERRORLEVEL% neq 0 (
        echo [ERROR] npm install 失败，请检查网络连接后重试。
        pause
        exit /b 1
    )
)

echo.
echo [3/3] 正在编译 Windows 安装包 (Setup .exe) 与免安装单文件版 (Portable .exe)...
echo       (若提示符号链接权限错误，请右键以【管理员身份运行】本脚本，或在 Windows 设置 - 开发者选项中开启开发人员模式)
call npm run dist:win
if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] 打包过程中出现错误。请尝试右键 build_windows.bat 选择【以管理员身份运行】再试一次！
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo   打包成功！安装包已生成在 dist\ 文件夹下：
echo     1. Somnus-2.1.0-x64-nsis.exe    (标准向导安装包，支持自选路径与桌面小狗快捷方式)
echo     2. Somnus-2.1.0-Portable.exe    (单文件绿色便携版，拷贝即用无需安装)
echo ============================================================================
explorer "%~dp0dist"
pause
