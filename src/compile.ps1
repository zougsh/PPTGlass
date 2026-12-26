# 编译单文件 exe：powershell -File src\compile.ps1（输出 ..\dist\PPTGlass.exe）
$ErrorActionPreference = 'Stop'
$src = Split-Path -Parent $MyInvocation.MyCommand.Path
$ahkRoot = 'D:\pywin\shared\tools\ahk'
$ahk2exe = "$ahkRoot\Ahk2Exe\Ahk2Exe.exe"
$base = "$ahkRoot\AutoHotkey\AutoHotkeyU64.exe"
if (!(Test-Path $ahk2exe) -or !(Test-Path $base)) {
    Write-Host "未找到 Ahk2Exe / AutoHotkey：请检查 $ahkRoot"; exit 1
}
$outDir = "$src\..\dist"
if (!(Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir | Out-Null }
$arg = "/in `"$src\pptglass.ahk`" /out `"$outDir\PPTGlass.exe`" /base `"$base`" /icon `"$src\pptglass_gold.ico`" /compress 0 /silent"
$p = Start-Process -FilePath $ahk2exe -ArgumentList $arg -Wait -PassThru
Write-Host ("Ahk2Exe exit=" + $p.ExitCode)
exit $p.ExitCode
