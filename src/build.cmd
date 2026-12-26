@echo off
rem 编译单文件 exe（公共工具链 D:\pywin\shared\tools\ahk；本目录需已含 alarm1.wav / alarm2.wav / pptglass_gold.ico）
rem 输出 ..\out\PPTGlass.exe（构建/运行时产物目录）
set AHK=D:\pywin\shared\tools\ahk
if not exist "%~dp0..\out" mkdir "%~dp0..\out"
"%AHK%\Ahk2Exe\Ahk2Exe.exe" /silent verbose /in "%~dp0pptglass.ahk" /out "%~dp0..\out\PPTGlass.exe" /base "%AHK%\AutoHotkey\AutoHotkeyU64.exe" /icon "%~dp0pptglass_gold.ico" /compress 0
echo done: ..\out\PPTGlass.exe
