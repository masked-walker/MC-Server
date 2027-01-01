param(
    [Parameter(Mandatory)]
    [ValidateSet('Start', 'Stop')]
    [string]$Action
)

$ErrorActionPreference = 'Stop'
$serverDir = [IO.Path]::GetFullPath($PSScriptRoot)
$java = [IO.Path]::GetFullPath((Join-Path $serverDir '..\JAVA8\Windows\bin\java.exe'))
$jar = 'forge-1.12.2-14.23.5.2854.jar'
$javaArguments = "-Xms4G -Xmx8G -Dterminal.jline=false -Dterminal.ansi=false -jar `"$jar`" nogui"

# Keep separate copies of the server from stopping each other.
$hasher = [Security.Cryptography.SHA256]::Create()
try {
    $pathBytes = [Text.Encoding]::UTF8.GetBytes($serverDir.ToUpperInvariant())
    $pipeName = 'Minecraft-Forge-' + [BitConverter]::ToString($hasher.ComputeHash($pathBytes)).Replace('-', '')
}
finally {
    $hasher.Dispose()
}

$pipe = $null
$server = $null
try {
    if ($Action -eq 'Stop') {
        $pipe = [IO.Pipes.NamedPipeClientStream]::new(
            '.', $pipeName, [IO.Pipes.PipeDirection]::In, [IO.Pipes.PipeOptions]::Asynchronous)
        try {
            $pipe.Connect(3000)
        }
        catch [TimeoutException] {
            throw 'No available server started with start_windows.bat in this folder. It may already be stopping.'
        }

        Write-Host 'Stop requested. Waiting for Forge to save and exit...'
        $reply = [byte[]]::new(1)
        $read = $pipe.ReadAsync($reply, 0, 1)
        if (-not $read.Wait(60000)) {
            throw 'Forge has not exited yet. The stop request was sent; check the server console.'
        }
        if ($read.Result -ne 1 -or $reply[0] -ne 1) {
            throw 'Forge did not confirm a clean exit. Check the server console and logs.'
        }
        Write-Host 'Forge stopped.'
        exit 0
    }

    foreach ($path in @($java, (Join-Path $serverDir $jar))) {
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
            throw "Required file not found: $path"
        }
    }

    # Local control channel for stop_windows.bat, accessible only to the same Windows account.
    $security = [IO.Pipes.PipeSecurity]::new()
    $user = [Security.Principal.WindowsIdentity]::GetCurrent().User
    $security.SetAccessRuleProtection($true, $false)
    $security.AddAccessRule([IO.Pipes.PipeAccessRule]::new(
        $user, [IO.Pipes.PipeAccessRights]::FullControl, [Security.AccessControl.AccessControlType]::Allow))
    try {
        $pipe = [IO.Pipes.NamedPipeServerStream]::new(
            $pipeName, [IO.Pipes.PipeDirection]::Out, 1, [IO.Pipes.PipeTransmissionMode]::Byte,
            [IO.Pipes.PipeOptions]::Asynchronous, 0, 0, $security)
    }
    catch [IO.IOException] {
        throw 'A server may already be running in this folder. Close it before starting another copy.'
    }
    $connection = $pipe.BeginWaitForConnection($null, $null)

    $info = [Diagnostics.ProcessStartInfo]::new($java, $javaArguments)
    $info.WorkingDirectory = $serverDir
    $info.UseShellExecute = $false
    $info.RedirectStandardInput = $true
    # Windows PowerShell can prepend a UTF-8 BOM to the first redirected command.
    if ([Console]::InputEncoding.CodePage -eq 65001 -and [Console]::InputEncoding.GetPreamble().Length -gt 0) {
        [Console]::InputEncoding = [Text.UTF8Encoding]::new($false)
    }
    $server = [Diagnostics.Process]::Start($info)

    # Forward commands typed in the start window as well as requests from stop_windows.bat.
    $useKeyboard = -not [Console]::IsInputRedirected
    $line = [Text.StringBuilder]::new()
    $stopping = $false
    while (-not $server.WaitForExit(50)) {
        if (-not $stopping -and $connection.IsCompleted) {
            $pipe.EndWaitForConnection($connection)
            $stopping = $true
            $server.StandardInput.WriteLine('stop')
            continue
        }
        if ($stopping -or -not $useKeyboard) { continue }
        try {
            if (-not [Console]::KeyAvailable) { continue }
            $key = [Console]::ReadKey($true)
        }
        catch [InvalidOperationException] {
            $useKeyboard = $false
            continue
        }
        catch [IO.IOException] {
            $useKeyboard = $false
            continue
        }
        switch ($key.Key) {
            'Enter' {
                [Console]::WriteLine()
                if ($line.Length -gt 0) { $server.StandardInput.WriteLine($line.ToString()) }
                [void]$line.Clear()
            }
            'Backspace' {
                if ($line.Length -gt 0) {
                    $line.Length--
                    [Console]::Write("`b `b")
                }
            }
            default {
                if (-not [char]::IsControl($key.KeyChar)) {
                    [void]$line.Append($key.KeyChar)
                    [Console]::Write($key.KeyChar)
                }
            }
        }
    }

    $exitCode = $server.ExitCode
    if ($stopping -and $exitCode -eq 0) {
        try {
            $pipe.WriteByte(1)
            $pipe.Flush()
        }
        catch [IO.IOException] {
            # The stop window may already have timed out or closed.
        }
    }
    exit $exitCode
}
catch {
    Write-Error -ErrorAction Continue $_.Exception.Message
    exit 1
}
finally {
    if ($null -ne $server) { $server.Dispose() }
    if ($null -ne $pipe) { $pipe.Dispose() }
}
