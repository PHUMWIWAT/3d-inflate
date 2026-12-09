<#
Particle dictionaries (.ypt) <-> CodeWalker XML, headless, through CodeWalker.Core.dll.
Windows PowerShell 5.1 (CodeWalker targets .NET Framework 4.7.2). Usually called by ptfx_ypt.py.

  -Mode find     -Gta <dir>                       list every .ypt in the game (path and size)
  -Mode extract  -Gta <dir> -Names a,b -Out <dir> game .ypt -> <Out>/<name>/<name>.ypt.xml (+ .dds)
  -Mode build    -Xml <file.ypt.xml> -Out <file.ypt>   XML (+ .dds next to it) -> .ypt
  -Mode dump     -Ypt <file.ypt> -Out <dir>        .ypt -> XML (used to check a build)

-CodeWalker <dir>: the folder with CodeWalker.Core.dll (else $env:CODEWALKER_DIR).
Prints "RESULT: OK" at the end, or "ERROR: ..." and exits 2.
#>
param(
    [Parameter(Mandatory = $true)][ValidateSet('find', 'extract', 'build', 'dump')][string]$Mode,
    [string]$CodeWalker = $env:CODEWALKER_DIR,
    [string]$Gta = $env:GTA5_DIR,
    [string]$Names = '',
    [string]$Xml = '',
    [string]$Ypt = '',
    [string]$Out = ''
)
$ErrorActionPreference = 'Stop'
function Fail($msg) { Write-Output "ERROR: $msg"; exit 2 }
foreach ($v in 'Xml', 'Ypt', 'Out') {
    $p = Get-Variable -Name $v -ValueOnly
    # .NET resolves relative paths against its own current directory, which is not reliable here
    if ($p -and -not [IO.Path]::IsPathRooted($p)) { Fail "-$v must be an absolute path: $p" }
}

try {
    if (-not $CodeWalker -or -not (Test-Path -LiteralPath (Join-Path $CodeWalker 'CodeWalker.Core.dll'))) {
        Fail "CodeWalker.Core.dll not found; pass -CodeWalker <folder> or set CODEWALKER_DIR"
    }
    [Reflection.Assembly]::LoadFrom((Join-Path $CodeWalker 'CodeWalker.Core.dll')) | Out-Null

    function Open-Game {
        if (-not $Gta -or -not (Test-Path -LiteralPath (Join-Path $Gta 'x64a.rpf'))) {
            Fail "GTA V folder not found (needs x64a.rpf); pass -Gta <folder> or set GTA5_DIR"
        }
        [CodeWalker.GameFiles.GTA5Keys]::LoadFromPath($Gta, '')
        $rm = New-Object CodeWalker.GameFiles.RpfManager
        $rm.Init($Gta, [Action[string]] { param($s) }, [Action[string]] { param($s) }, $false, $true)
        return $rm
    }

    switch ($Mode) {
        'find' {
            $rm = Open-Game
            foreach ($r in $rm.AllRpfs) {
                foreach ($e in $r.AllEntries) { if ($e.Name -like '*.ypt') { "$($e.Path)`t$($e.GetFileSize())" } }
            }
        }
        'extract' {
            if (-not $Names -or -not $Out) { Fail "extract needs -Names and -Out" }
            $rm = Open-Game
            $index = @{}
            foreach ($r in $rm.AllRpfs) {
                foreach ($e in $r.AllEntries) {
                    if ($e.Name -like '*.ypt') {
                        $n = $e.Name.Substring(0, $e.Name.Length - 4).ToLower()
                        # base game first, later DLC/patch entries win (closest to what the game loads)
                        $index[$n] = $e
                    }
                }
            }
            foreach ($n in ($Names -split ',' | ForEach-Object { $_.Trim().ToLower() } | Where-Object { $_ })) {
                $e = $index[$n]
                if (-not $e) { Fail "no $n.ypt in the game files" }
                $y = New-Object CodeWalker.GameFiles.YptFile
                $y.Load($e.File.ExtractFile($e), $e)
                $d = Join-Path $Out $n
                New-Item -ItemType Directory -Force -Path $d | Out-Null
                $text = [CodeWalker.GameFiles.YptXml]::GetXml($y, $d)
                [IO.File]::WriteAllText((Join-Path $d "$n.ypt.xml"), $text)
                "extracted $n from $($e.Path): $($y.AllEffects.Length) effects -> $d"
            }
        }
        'build' {
            if (-not $Xml -or -not $Out) { Fail "build needs -Xml and -Out" }
            $doc = New-Object System.Xml.XmlDocument
            $doc.Load($Xml)
            $folder = Split-Path -Parent $Xml
            $data = [CodeWalker.GameFiles.XmlMeta]::GetYptData($doc, $folder)
            if (-not $data -or $data.Length -eq 0) { Fail "CodeWalker returned no data for $Xml" }
            [IO.File]::WriteAllBytes($Out, $data)
            "built $Out ($($data.Length) bytes)"
        }
        'dump' {
            if (-not $Ypt -or -not $Out) { Fail "dump needs -Ypt and -Out" }
            $bytes = [IO.File]::ReadAllBytes($Ypt)
            $name = [IO.Path]::GetFileName($Ypt)
            $entry = [CodeWalker.GameFiles.RpfFile]::CreateResourceFileEntry([ref]$bytes, 0)
            $entry.Name = $name
            $bytes = [CodeWalker.GameFiles.ResourceBuilder]::Decompress($bytes)
            $y = New-Object CodeWalker.GameFiles.YptFile
            $y.Load($bytes, $entry)
            New-Item -ItemType Directory -Force -Path $Out | Out-Null
            $text = [CodeWalker.GameFiles.YptXml]::GetXml($y, $Out)
            [IO.File]::WriteAllText((Join-Path $Out "$name.xml"), $text)
            "dumped ${Ypt}: $($y.AllEffects.Length) effects -> $Out"
        }
    }
    Write-Output "RESULT: OK"
}
catch {
    Write-Output "ERROR: $($_.Exception.Message)"
    if ($_.Exception.InnerException) { Write-Output "  inner: $($_.Exception.InnerException.Message)" }
    exit 2
}
