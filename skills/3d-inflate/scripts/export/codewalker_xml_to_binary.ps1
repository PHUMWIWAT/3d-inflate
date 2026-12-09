<#
.SYNOPSIS
  Convert CodeWalker XML (.ycd.xml, .ydr.xml, .ytyp.xml ...) to binary game files with the user's
  own CodeWalker.Core.dll, headless. Made for the clip dictionaries Sollumz 2.9 writes only as XML.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts/export/codewalker_xml_to_binary.ps1 `
      -CodeWalker "C:\Tools\CodeWalker" -Path out\anim_props\stream\treasure_chest.ycd.xml

.NOTES
  Uses CodeWalker's RPF Explorer "Import XML" code path (XmlMeta.GetXMLFormat + XmlMeta.GetData).
  Tested with CodeWalker 30 on a .ycd.xml from sollumz_export_animated.py (examples/lantern_post).
  Windows PowerShell 5.1 cannot start a script whose own path has [ ] in it ("wildcard character
  pattern is not valid"): cd to the repository and pass the script as a relative path.
  Needs Windows PowerShell 5.1 (.NET Framework) and a CodeWalker build whose CodeWalker.Core.dll
  targets .NET Framework. If loading or converting fails, use CodeWalker RPF Explorer > Import XML
  by hand (references/rigging-animation.md, YCD to binary).
  Writes the binary next to the XML (treasure_chest.ycd) and, with -RemoveXml, deletes the XML.
  Exit code: 0 = converted, 1 = some files failed, 2 = setup error.
#>
param(
    [Parameter(Mandatory = $true)][string]$CodeWalker,
    [Parameter(Mandatory = $true)][string[]]$Path,
    [switch]$RemoveXml
)

$ErrorActionPreference = 'Stop'
$dll = Join-Path $CodeWalker 'CodeWalker.Core.dll'
if (-not (Test-Path -LiteralPath $dll)) {
    Write-Output "ERROR: CodeWalker.Core.dll not found in $CodeWalker (pass the CodeWalker program folder)"
    exit 2
}

# CodeWalker.Core loads its dependencies (SharpDX ...) from its own folder
$cwDir = (Resolve-Path -LiteralPath $CodeWalker).Path
[AppDomain]::CurrentDomain.add_AssemblyResolve({
    param($s, $e)
    $name = (New-Object System.Reflection.AssemblyName($e.Name)).Name
    $dllPath = Join-Path $cwDir "$name.dll"
    if (Test-Path -LiteralPath $dllPath) { return [System.Reflection.Assembly]::LoadFrom($dllPath) }
    return $null
})

try {
    [void][System.Reflection.Assembly]::LoadFrom((Resolve-Path -LiteralPath $dll).Path)
    $xmlMeta = [Type]::GetType('CodeWalker.GameFiles.XmlMeta, CodeWalker.Core')
    if ($null -eq $xmlMeta) { throw 'type CodeWalker.GameFiles.XmlMeta not found' }
} catch {
    Write-Output "ERROR: could not load CodeWalker.Core ($($_.Exception.Message)). Use RPF Explorer > Import XML instead."
    exit 2
}

$failed = 0
foreach ($item in $Path) {
    # literal first: folders like E:\[FIVEM-FILES] or [PROJECT] are not wildcards
    $files = if (Test-Path -LiteralPath $item) { Resolve-Path -LiteralPath $item } else { Resolve-Path $item }
    foreach ($file in $files) {
        $xmlPath = $file.Path
        $name = [IO.Path]::GetFileName($xmlPath)
        try {
            $trim = 0
            $format = $xmlMeta::GetXMLFormat($name.ToLowerInvariant(), [ref]$trim)
            if ($trim -le 0) { throw "not a CodeWalker XML file name (expected *.ycd.xml, *.ydr.xml ...)" }
            $doc = New-Object System.Xml.XmlDocument
            $doc.Load($xmlPath)
            $outPath = $xmlPath.Substring(0, $xmlPath.Length - 4)          # drop ".xml"
            $folderIn = $xmlPath.Substring(0, $xmlPath.Length - $trim)     # textures folder for .ydr/.yft
            $data = $xmlMeta::GetData($doc, $format, $folderIn)
            if ($null -eq $data -or $data.Length -eq 0) { throw 'CodeWalker returned no data' }
            [IO.File]::WriteAllBytes($outPath, $data)
            Write-Output ("wrote: {0}  ({1:N0} bytes, {2})" -f $outPath, $data.Length, $format)
            if ($RemoveXml) { Remove-Item -LiteralPath $xmlPath }
        } catch {
            $failed++
            Write-Output "failed: $xmlPath  ($($_.Exception.Message))"
        }
    }
}
if ($failed) { Write-Output "RESULT: PROBLEMS"; exit 1 }
Write-Output "RESULT: OK"
exit 0
