#Requires -Version 5.1

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$userArguments = @($args)

function Invoke-InitProcess {
    param(
        [System.Diagnostics.ProcessStartInfo]$StartInfo,
        [switch]$Quiet
    )

    $StartInfo.RedirectStandardOutput = $Quiet.IsPresent
    $StartInfo.RedirectStandardError = $Quiet.IsPresent
    $process = [System.Diagnostics.Process]::Start($StartInfo)
    try {
        if ($Quiet) {
            $stdout = $process.StandardOutput.ReadToEndAsync()
            $stderr = $process.StandardError.ReadToEndAsync()
        }
        $process.WaitForExit()
        if ($Quiet) {
            $null = $stdout.GetAwaiter().GetResult()
            $null = $stderr.GetAwaiter().GetResult()
        }
        return $process.ExitCode
    }
    finally {
        $process.Dispose()
    }
}

try {
    if ([System.Environment]::OSVersion.Platform -ne [System.PlatformID]::Win32NT) {
        throw 'This initialization script requires Windows.'
    }

    $projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\..')).ProviderPath
    $venvPath = Join-Path $projectRoot '.venv'
    $venvConfig = Join-Path $venvPath 'pyvenv.cfg'
    $venvPython = Join-Path $venvPath 'Scripts\python.exe'
    $requirements = Join-Path $projectRoot 'requirements.txt'
    $initializer = Join-Path $PSScriptRoot 'initialize.py'

    Push-Location -LiteralPath $projectRoot
    try {
        if (-not (Test-Path -LiteralPath $initializer -PathType Leaf)) {
            throw "Initialization script is missing: $initializer"
        }

        $venvLock = Join-Path $projectRoot '.venv-setup.lock'
        $stagedLock = Join-Path $projectRoot ('.venv-setup-{0}.lock' -f [Guid]::NewGuid().ToString('N'))
        $null = [System.IO.Directory]::CreateDirectory($stagedLock)
        try {
            # A same-directory move on Windows fails atomically if the lock exists.
            [System.IO.Directory]::Move($stagedLock, $venvLock)
        }
        catch {
            [System.IO.Directory]::Delete($stagedLock)
            $win32Error = $_.Exception.GetBaseException().HResult -band 0xffff
            if ($win32Error -in @(80, 183) -or (Test-Path -LiteralPath $venvLock)) {
                throw "Another initialization holds the virtual environment lock: $venvLock"
            }
            throw
        }

        try {
            # Listing the entry also detects files and dangling links named .venv.
            if ([System.IO.Directory]::GetFileSystemEntries($projectRoot, '.venv').Length -eq 0) {
                $bootstrap = [System.Diagnostics.ProcessStartInfo]::new()
                $bootstrap.WorkingDirectory = $projectRoot
                $bootstrap.UseShellExecute = $false
                $bootstrap.EnvironmentVariables['PYTHON_MANAGER_AUTOMATIC_INSTALL'] = 'false'
                $bootstrap.EnvironmentVariables.Remove('PYLAUNCHER_ALLOW_INSTALL')
                $bootstrap.EnvironmentVariables.Remove('PYLAUNCHER_ALWAYS_INSTALL')
                $bootstrap.EnvironmentVariables.Remove('PYLAUNCHER_DRYRUN')
                $foundBootstrap = $false

                foreach ($name in @('py.exe', 'python.exe', 'python3.exe')) {
                    $candidate = Get-Command -Name $name -CommandType Application -TotalCount 1 -ErrorAction SilentlyContinue
                    if (-not $candidate) {
                        continue
                    }

                    $launcherPrefix = ''
                    if ($name -eq 'py.exe') {
                        $launcherPrefix = '-3 '
                    }

                    # Probe the standard venv module without creating anything.
                    $bootstrap.FileName = $candidate.Source
                    $bootstrap.Arguments = $launcherPrefix + '-m venv --help'
                    try {
                        $probeExitCode = Invoke-InitProcess -StartInfo $bootstrap -Quiet
                    }
                    catch [System.ComponentModel.Win32Exception] {
                        continue
                    }
                    if ($probeExitCode -eq 0) {
                        $foundBootstrap = $true
                        break
                    }
                }

                if (-not $foundBootstrap) {
                    throw 'Python 3 with the venv module is required to create .venv. Tried py.exe -3, python.exe, and python3.exe.'
                }

                $bootstrap.Arguments = $launcherPrefix + ('-m venv "{0}"' -f $venvPath)
                $exitCode = Invoke-InitProcess -StartInfo $bootstrap
                if ($exitCode -ne 0) {
                    exit $exitCode
                }
            }

            if (-not (Test-Path -LiteralPath $venvConfig -PathType Leaf) -or
                -not (Test-Path -LiteralPath $venvPython -PathType Leaf) -or
                -not (Select-String -LiteralPath $venvConfig -Pattern '^\s*home\s*=\s*\S' -Quiet)) {
                throw "Invalid Windows virtual environment at '$venvPath'. Expected pyvenv.cfg and Scripts\python.exe."
            }

            & $venvPython --version > $null
            if ($LASTEXITCODE -ne 0) {
                exit $LASTEXITCODE
            }

            if ((Test-Path -LiteralPath $requirements -PathType Leaf) -and
                (Get-Item -LiteralPath $requirements).Length -gt 0) {
                & $venvPython -m pip install -r $requirements
                if ($LASTEXITCODE -ne 0) {
                    exit $LASTEXITCODE
                }
            }
        }
        finally {
            [System.IO.Directory]::Delete($venvLock)
        }

        # Encode the initializer path and user arguments for the Windows C
        # runtime, including empty strings, quotes, and trailing backslashes.
        $quotedArguments = foreach ($argument in (@($initializer) + $userArguments)) {
            $escaped = ([string]$argument) -replace '(\\*)"', '${1}${1}\"'
            $escaped = $escaped -replace '(\\+)\z', '${1}${1}'
            '"' + $escaped + '"'
        }

        $startInfo = [System.Diagnostics.ProcessStartInfo]::new()
        $startInfo.FileName = $venvPython
        $startInfo.Arguments = $quotedArguments -join ' '
        $startInfo.WorkingDirectory = $projectRoot
        $startInfo.UseShellExecute = $false
        $exitCode = Invoke-InitProcess -StartInfo $startInfo
    }
    finally {
        Pop-Location
    }

    exit $exitCode
}
catch {
    Write-Error -ErrorRecord $_ -ErrorAction Continue
    exit 1
}
