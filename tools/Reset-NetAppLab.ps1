<#
.SYNOPSIS
    WSL 学習用ディストリビューション NetAppLab を初期状態に戻す。

.DESCRIPTION
    NetAppLab の登録を解除（VHDX ごと削除）し、ゴールデンイメージ
    C:\wsl-backup\netapplab_base.tar から作り直す。
    学習ガイド（NA-WSL-2026-001）第6章「学習専用環境の作成とリセット」に対応。

    NetAppLab 内のデータはすべて失われる。NetAppLab 以外の
    ディストリビューション（OracleLinux_9_1 / AlmaLinux-9 / docker-desktop）には
    一切触れない。

.PARAMETER Force
    確認プロンプトを出さずに実行する。
#>
[CmdletBinding()]
param(
    [switch]$Force
)

$ErrorActionPreference = 'Stop'

function Pause-IfInteractive([string]$Message = 'Enter で終了') {
    # -Force で自動実行するとき、および非対話ホストでは待たない
    if ($Force) { return }
    try { Read-Host $Message | Out-Null } catch { }
}

$DistroName = 'NetAppLab'
$BaseImage  = 'C:\wsl-backup\netapplab_base.tar'
$InstallDir = 'C:\wsl\NetAppLab'
$DefaultUser = 'admin'

function Write-Step([string]$Message) {
    Write-Host ''
    Write-Host "== $Message" -ForegroundColor Cyan
}

Write-Host '============================================================'
Write-Host ' WSL 学習環境 NetAppLab リセット' -ForegroundColor Yellow
Write-Host '============================================================'
Write-Host ''
Write-Host "  対象            : $DistroName"
Write-Host "  ゴールデンイメージ: $BaseImage"
Write-Host "  再作成先        : $InstallDir"
Write-Host ''
Write-Host '  NetAppLab 内のデータはすべて失われます。' -ForegroundColor Red
Write-Host '  他のディストリビューションには影響しません。'
Write-Host ''

if (-not (Test-Path $BaseImage)) {
    Write-Host "ゴールデンイメージが見つかりません: $BaseImage" -ForegroundColor Red
    Write-Host '先に次のコマンドでベースを作成してください:' -ForegroundColor Red
    Write-Host '  wsl --export OracleLinux_9_1 C:\wsl-backup\netapplab_base.tar'
    Pause-IfInteractive '  Enter で終了'
    exit 1
}

if (-not $Force) {
    $answer = Read-Host '  リセットを実行しますか? (yes と入力)'
    if ($answer -ne 'yes') {
        Write-Host '  中止しました。' -ForegroundColor Yellow
        Pause-IfInteractive '  Enter で終了'
        exit 0
    }
}

$sw = [Diagnostics.Stopwatch]::StartNew()

Write-Step "$DistroName を停止"
wsl.exe --terminate $DistroName 2>$null | Out-Null
Write-Host '  done'

$registered = (wsl.exe -l -q) -replace "`0", '' -split "`r?`n" |
    ForEach-Object { $_.Trim() } | Where-Object { $_ }

if ($registered -contains $DistroName) {
    Write-Step "$DistroName の登録を解除"
    wsl.exe --unregister $DistroName
    Write-Host '  done'
} else {
    Write-Step "$DistroName は未登録（スキップ）"
}

if (Test-Path $InstallDir) {
    Remove-Item $InstallDir -Recurse -Force -ErrorAction SilentlyContinue
}
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null

Write-Step 'ゴールデンイメージからインポート'
wsl.exe --import $DistroName $InstallDir $BaseImage --version 2
Write-Host '  done'

Write-Step '既定ユーザーと systemd を設定'
$conf = @"
[boot]
systemd=true

[user]
default=$DefaultUser

[network]
generateResolvConf=true
generateHosts=true

[automount]
enabled=true
options="metadata,umask=22,fmask=11"
"@
$conf = $conf -replace "`r`n", "`n"
$conf | wsl.exe -d $DistroName -u root -- tee /etc/wsl.conf | Out-Null
wsl.exe --terminate $DistroName | Out-Null
Write-Host '  done'

$sw.Stop()

Write-Step '確認'
wsl.exe -l -v
Write-Host ''
wsl.exe -d $DistroName -- sh -c 'echo "  user   : $(whoami)"; echo "  init   : $(ps -p 1 -o comm=)"; echo "  distro : $(. /etc/os-release; echo $PRETTY_NAME)"'

Write-Host ''
Write-Host "完了（$([math]::Round($sw.Elapsed.TotalSeconds,1)) 秒）" -ForegroundColor Green
Write-Host ''
Pause-IfInteractive
