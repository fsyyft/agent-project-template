#Requires -Version 5.1

[CmdletBinding()]
param(
    [ValidateNotNullOrEmpty()]
    [string]$Ref = 'develop'
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$source = 'https://github.com/fsyyft/agent-project-template.git'
$clonePath = $null
$exportPath = $null
$gitEnvironment = @{}

try {
    if ([System.Environment]::OSVersion.Platform -ne [System.PlatformID]::Win32NT) {
        throw '此脚本适用于 Windows。macOS 和 Linux 请使用 bootstrap.sh。'
    }

    # 在下载前检查当前目录，隐藏文件也计入目录内容。
    $location = Get-Location
    if ($location.Provider.Name -ne 'FileSystem') {
        throw '请切换到一个空的文件系统目录后再运行此脚本。'
    }
    $target = $location.ProviderPath
    if ([System.IO.Directory]::GetFileSystemEntries($target).Length -ne 0) {
        throw "当前目录必须为空。检测到已有内容：$target"
    }

    $gitCommand = Get-Command -Name git.exe -CommandType Application -TotalCount 1 -ErrorAction SilentlyContinue
    if (-not $gitCommand) {
        throw '未找到 Git，请先安装 Git。'
    }
    $git = $gitCommand.Source
    # 在调用外部命令前排除双引号，避免 Windows 参数解析改变引用名称。
    if ($Ref.Contains('"')) {
        throw "分支或标签名称无效：$Ref"
    }
    & $git check-ref-format "refs/heads/$Ref"
    if ($LASTEXITCODE -ne 0) {
        throw "分支或标签名称无效：$Ref"
    }

    # 暂时清除继承的仓库路径，保留 Git 配置，例如 URL 重写。
    $localGitVariables = & $git rev-parse --local-env-vars
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
    foreach ($name in $localGitVariables) {
        $value = [System.Environment]::GetEnvironmentVariable($name)
        if ($null -ne $value -and $name -notlike 'GIT_CONFIG*') {
            $gitEnvironment[$name] = $value
            Remove-Item -LiteralPath "Env:\$name"
        }
    }

    # 浅克隆到系统临时目录，从索引导出所选版本的跟踪文件。
    $clonePath = Join-Path ([System.IO.Path]::GetTempPath()) ('agent-template-' + [Guid]::NewGuid().ToString('N'))
    $null = [System.IO.Directory]::CreateDirectory($clonePath)
    & $git clone --depth 1 --no-checkout "--branch=$Ref" -- $source $clonePath
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
    & $git -C $clonePath read-tree HEAD
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }

    if ([System.IO.Directory]::GetFileSystemEntries($target).Length -ne 0) {
        throw "当前目录必须为空。检测到已有内容：$target"
    }
    # 在目标目录内暂存文件，便于在同一卷上移动，并拒绝覆盖同名路径。
    $exportPath = Join-Path $target ('.agent-template-' + [Guid]::NewGuid().ToString('N'))
    $null = [System.IO.Directory]::CreateDirectory($exportPath)
    & $git -C $clonePath checkout-index --all "--prefix=$exportPath/"
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }

    $initializer = '.agents\scripts\init-project\init-windows.ps1'
    if (-not [System.IO.File]::Exists((Join-Path $exportPath $initializer))) {
        throw "模板分支或标签 $Ref 中缺少初始化脚本：$initializer"
    }
    & $git init --quiet --template= -- $exportPath
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }

    # 移入文件前，确认目标目录里仍然只有本次创建的暂存目录。
    $targetEntries = [System.IO.Directory]::GetFileSystemEntries($target)
    if ($targetEntries.Length -ne 1 -or
        [System.IO.Path]::GetFileName($targetEntries[0]) -cne [System.IO.Path]::GetFileName($exportPath)) {
        throw "当前目录必须为空。检测到已有内容：$target"
    }
    foreach ($entry in [System.IO.Directory]::GetFileSystemEntries($exportPath)) {
        $destination = Join-Path $target ([System.IO.Path]::GetFileName($entry))
        if ([System.IO.Directory]::Exists($entry)) {
            [System.IO.Directory]::Move($entry, $destination)
        }
        else {
            [System.IO.File]::Move($entry, $destination)
        }
    }

    # 移除空的暂存目录，再从最终位置执行项目初始化。
    [System.IO.Directory]::Delete($exportPath)
    $exportPath = $null
    $initExitCode = 1
    try {
        & (Join-Path $target $initializer)
        $initExitCode = $LASTEXITCODE
    }
    finally {
        if ($initExitCode -ne 0) {
            Write-Warning "项目文件已保留。修复上述错误后，在 '$target' 重新运行：.\$initializer"
        }
    }
    if ($initExitCode -eq 0) {
        # 初始化成功后保留空 README，供新项目填写自己的说明。
        $readme = Get-Item -LiteralPath (Join-Path $target 'README.md') -Force
        if ($readme.PSIsContainer -or ($readme.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "项目的 README 必须是普通文件：$($readme.FullName)"
        }
        $stream = [IO.File]::Open($readme.FullName, [IO.FileMode]::Truncate, [IO.FileAccess]::Write)
        $stream.Dispose()
        Write-Host "本地项目已初始化：$target"
    }
    exit $initExitCode
}
catch {
    Write-Error "模板初始化失败：$($_.Exception.Message)" -ErrorAction Continue
    exit 1
}
finally {
    # 清理本次创建的临时目录，并恢复调用者的 Git 环境变量。
    if ($exportPath -and [System.IO.Directory]::Exists($exportPath)) {
        try {
            [System.IO.Directory]::Delete($exportPath, $true)
        }
        catch {
            Write-Warning "无法清理暂存目录 '$exportPath'：$_"
        }
    }
    if ($clonePath -and [System.IO.Directory]::Exists($clonePath)) {
        try {
            Remove-Item -LiteralPath $clonePath -Force -Recurse
        }
        catch {
            Write-Warning "无法清理模板下载目录 '$clonePath'：$_"
        }
    }
    foreach ($name in $gitEnvironment.Keys) {
        [System.Environment]::SetEnvironmentVariable($name, $gitEnvironment[$name])
    }
}
