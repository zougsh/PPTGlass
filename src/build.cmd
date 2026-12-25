@echo off
rem 编译单文件 exe（公共工具链 D:\pywin\shared\tools\ahk；本目录需已含 alarm1.wav / alarm2.wav / pptglass_gold.ico）
set AHK=D:\pywin\shared\tools\ahk
"%AHK%\Ahk2Exe\Ahk2Exe.exe" /silent verbose /in "%~dp0pptglass.ahk" /out "%~dp0..\PPTGlass.exe" /base "%AHK%\AutoHotkey\AutoHotkeyU64.exe" /icon "%~dp0pptglass_gold.ico" /compress 0
echo done: ..\PPTGlass.exe
