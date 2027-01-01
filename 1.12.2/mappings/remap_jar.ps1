param(
    [string]$InputJar,
    [string]$OutputJar
)

$ErrorActionPreference = 'Stop'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$mappingsDir = Join-Path $scriptDir 'stable_39'

function Find-FirstExistingPath {
    param([string[]]$Candidates)
    foreach ($candidate in $Candidates) {
        $full = [IO.Path]::GetFullPath($candidate)
        if (Test-Path -LiteralPath $full) {
            return $full
        }
    }
    return $null
}

function Read-U2([IO.BinaryReader]$Reader) {
    return ([int]$Reader.ReadByte() -shl 8) -bor [int]$Reader.ReadByte()
}

function Read-U4([IO.BinaryReader]$Reader) {
    return ([int]$Reader.ReadByte() -shl 24) -bor ([int]$Reader.ReadByte() -shl 16) -bor ([int]$Reader.ReadByte() -shl 8) -bor [int]$Reader.ReadByte()
}

function Get-ClassMemberRefs {
    param([byte[]]$Bytes)

    $stream = New-Object IO.MemoryStream(, $Bytes)
    $reader = New-Object IO.BinaryReader($stream)
    try {
        if ((Read-U4 $reader) -ne 0xCAFEBABE) {
            return @()
        }

        [void](Read-U2 $reader)
        [void](Read-U2 $reader)
        $cpCount = Read-U2 $reader
        $cp = New-Object object[] $cpCount

        for ($i = 1; $i -lt $cpCount; $i++) {
            $tag = $reader.ReadByte()
            switch ($tag) {
                1 {
                    $len = Read-U2 $reader
                    $cp[$i] = @{ Tag = 1; Text = [Text.Encoding]::UTF8.GetString($reader.ReadBytes($len)) }
                }
                3 { [void]$reader.ReadBytes(4); $cp[$i] = @{ Tag = 3 } }
                4 { [void]$reader.ReadBytes(4); $cp[$i] = @{ Tag = 4 } }
                5 { [void]$reader.ReadBytes(8); $cp[$i] = @{ Tag = 5 }; $i++ }
                6 { [void]$reader.ReadBytes(8); $cp[$i] = @{ Tag = 6 }; $i++ }
                7 { $cp[$i] = @{ Tag = 7; Name = Read-U2 $reader } }
                8 { [void](Read-U2 $reader); $cp[$i] = @{ Tag = 8 } }
                9 { $cp[$i] = @{ Tag = 9; ClassIndex = Read-U2 $reader; NameTypeIndex = Read-U2 $reader } }
                10 { $cp[$i] = @{ Tag = 10; ClassIndex = Read-U2 $reader; NameTypeIndex = Read-U2 $reader } }
                11 { $cp[$i] = @{ Tag = 11; ClassIndex = Read-U2 $reader; NameTypeIndex = Read-U2 $reader } }
                12 { $cp[$i] = @{ Tag = 12; Name = Read-U2 $reader; Desc = Read-U2 $reader } }
                15 { [void]$reader.ReadBytes(3); $cp[$i] = @{ Tag = 15 } }
                16 { [void](Read-U2 $reader); $cp[$i] = @{ Tag = 16 } }
                18 { [void]$reader.ReadBytes(4); $cp[$i] = @{ Tag = 18 } }
                default { throw "Unknown class constant pool tag $tag." }
            }
        }

        $refs = @()
        for ($i = 1; $i -lt $cpCount; $i++) {
            $entry = $cp[$i]
            if ($null -eq $entry) { continue }
            if ($entry.Tag -in 9, 10, 11) {
                $owner = $cp[$cp[$entry.ClassIndex].Name].Text
                $nameType = $cp[$entry.NameTypeIndex]
                $refs += [pscustomobject]@{
                    Kind  = $(if ($entry.Tag -eq 9) { 'FD' } else { 'MD' })
                    Owner = $owner
                    Name  = $cp[$nameType.Name].Text
                    Desc  = $cp[$nameType.Desc].Text
                }
            }
        }
        return $refs
    }
    finally {
        $reader.Close()
        $stream.Close()
    }
}

function New-SrgToMcpMapping {
    param(
        [string]$MappingsDir,
        [string]$InputJarPath,
        [string]$OutputMappingPath
    )

    $methods = @{}
    Import-Csv (Join-Path $MappingsDir 'methods.csv') | ForEach-Object { $methods[$_.searge] = $_.name }
    $fields = @{}
    Import-Csv (Join-Path $MappingsDir 'fields.csv') | ForEach-Object { $fields[$_.searge] = $_.name }

    $classes = New-Object 'System.Collections.Generic.HashSet[string]'
    $lines = New-Object System.Collections.Generic.List[string]

    Get-Content -LiteralPath (Join-Path $MappingsDir 'joined.srg') | ForEach-Object {
        $line = $_
        if ($line.StartsWith('CL: ')) {
            $parts = $line.Substring(4).Split(' ')
            [void]$classes.Add($parts[1])
        }
        elseif ($line.StartsWith('FD: ')) {
            $parts = $line.Substring(4).Split(' ')
            $right = $parts[1]
            $slash = $right.LastIndexOf('/')
            $owner = $right.Substring(0, $slash)
            $srgName = $right.Substring($slash + 1)
            $mcpName = $(if ($fields.ContainsKey($srgName)) { $fields[$srgName] } else { $srgName })
            [void]$classes.Add($owner)
            $lines.Add("FD: $owner/$srgName $owner/$mcpName")
        }
        elseif ($line.StartsWith('MD: ')) {
            $parts = $line.Substring(4).Split(' ')
            $right = $parts[2]
            $desc = $parts[3]
            $slash = $right.LastIndexOf('/')
            $owner = $right.Substring(0, $slash)
            $srgName = $right.Substring($slash + 1)
            $mcpName = $(if ($methods.ContainsKey($srgName)) { $methods[$srgName] } else { $srgName })
            [void]$classes.Add($owner)
            $lines.Add("MD: $owner/$srgName $desc $owner/$mcpName $desc")
        }
    }

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip = [IO.Compression.ZipFile]::OpenRead($InputJarPath)
    try {
        foreach ($entry in $zip.Entries) {
            if ($entry.FullName -notlike '*.class') { continue }
            $entryStream = $entry.Open()
            $memory = New-Object IO.MemoryStream
            try {
                $entryStream.CopyTo($memory)
                foreach ($ref in (Get-ClassMemberRefs $memory.ToArray())) {
                    if ($ref.Kind -eq 'MD' -and $methods.ContainsKey($ref.Name)) {
                        $mcpName = $methods[$ref.Name]
                        $lines.Add("MD: $($ref.Owner)/$($ref.Name) $($ref.Desc) $($ref.Owner)/$mcpName $($ref.Desc)")
                    }
                    elseif ($ref.Kind -eq 'FD' -and $fields.ContainsKey($ref.Name)) {
                        $mcpName = $fields[$ref.Name]
                        $lines.Add("FD: $($ref.Owner)/$($ref.Name) $($ref.Owner)/$mcpName")
                    }
                }
            }
            finally {
                $memory.Close()
                $entryStream.Close()
            }
        }
    }
    finally {
        $zip.Dispose()
    }

    $all = New-Object System.Collections.Generic.List[string]
    foreach ($className in ($classes | Sort-Object)) {
        $all.Add("CL: $className $className")
    }
    $all.AddRange($lines)
    [IO.File]::WriteAllLines($OutputMappingPath, $all)
}

if ([string]::IsNullOrWhiteSpace($InputJar)) {
    Write-Host 'Drag a JAR onto remap_jar.bat, or run:'
    Write-Host '  remap_jar.bat "path\to\mod.jar"'
    $InputJar = Read-Host 'JAR path'
}

if ([string]::IsNullOrWhiteSpace($InputJar)) {
    throw 'No JAR path given.'
}

$InputJar = [IO.Path]::GetFullPath($InputJar.Trim('"'))
if (-not (Test-Path -LiteralPath $InputJar)) {
    throw "Input JAR not found: $InputJar"
}
if ([IO.Path]::GetExtension($InputJar) -ne '.jar') {
    throw "Input file must be a .jar: $InputJar"
}

if ([string]::IsNullOrWhiteSpace($OutputJar)) {
    $OutputJar = Join-Path ([IO.Path]::GetDirectoryName($InputJar)) ([IO.Path]::GetFileNameWithoutExtension($InputJar) + '-mcp.jar')
}
else {
    $OutputJar = [IO.Path]::GetFullPath($OutputJar.Trim('"'))
}

if ([string]::Equals($InputJar, $OutputJar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Output JAR must be different from the input JAR.'
}

$javaExe = Find-FirstExistingPath @(
    (Join-Path $scriptDir '..\..\JAVA8\Windows\bin\java.exe'),
    (Join-Path $scriptDir '..\JAVA8\Windows\bin\java.exe')
)
$specialSource = Find-FirstExistingPath @(
    (Join-Path $scriptDir 'SpecialSource-1.11.0-shaded.jar'),
    (Join-Path $scriptDir '..\..\JAVA8\SpecialSource-1.11.0-shaded.jar'),
    (Join-Path $scriptDir '..\JAVA8\SpecialSource-1.11.0-shaded.jar')
)

if (-not $javaExe) {
    throw 'Java 8 not found. Put it under JAVA8\Windows\bin\java.exe.'
}
if (-not $specialSource) {
    throw 'SpecialSource-1.11.0-shaded.jar not found.'
}

foreach ($required in @('joined.srg', 'methods.csv', 'fields.csv')) {
    $requiredPath = Join-Path $mappingsDir $required
    if (-not (Test-Path -LiteralPath $requiredPath)) {
        throw "Missing mapping file: $requiredPath"
    }
}

$outputDir = [IO.Path]::GetDirectoryName($OutputJar)
if (-not (Test-Path -LiteralPath $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir | Out-Null
}

$tempMapping = Join-Path $env:TEMP ('srg-mcp-' + [guid]::NewGuid().ToString('N') + '.srg')
try {
    Write-Host "Input:    $InputJar"
    Write-Host "Output:   $OutputJar"
    Write-Host "Java:     $javaExe"
    Write-Host "Tool:     $specialSource"
    Write-Host "Mappings: $mappingsDir"
    Write-Host ''
    Write-Host 'Building SRG to MCP mappings...'
    New-SrgToMcpMapping -MappingsDir $mappingsDir -InputJarPath $InputJar -OutputMappingPath $tempMapping

    & $javaExe -jar $specialSource -i $InputJar -o $OutputJar -m $tempMapping
    if ($LASTEXITCODE -ne 0) {
        throw "SpecialSource failed with exit code $LASTEXITCODE."
    }
    if (-not (Test-Path -LiteralPath $OutputJar)) {
        throw 'Remap finished, but the output JAR was not created.'
    }

    Write-Host ''
    Write-Host 'Remap finished:'
    Write-Host "  $OutputJar"
}
finally {
    if (Test-Path -LiteralPath $tempMapping) {
        Remove-Item -LiteralPath $tempMapping -Force
    }
}
