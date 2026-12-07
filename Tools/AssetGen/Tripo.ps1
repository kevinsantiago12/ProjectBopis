<#
.SYNOPSIS
    Calls the Tripo3D API (v3) directly: balance, text/image to model, retopology, convert, status, download.

.DESCRIPTION
    No third-party server: plain HTTPS to https://openapi.tripo3d.ai/v3 (docs: https://developers.tripo3d.ai/).

    The API key is never passed on the command line or kept in the repo. It is read from, in order:
      1. the TRIPO_API_KEY environment variable
      2. the file %USERPROFILE%\.tripo\api_key (one line, the key only)
      3. the file Saved/Tripo/api_key in the project (Saved is git-ignored)

    Anything that spends credits (text, image, lowpoly, convert) only prints what it would send, plus the balance,
    unless -Yes is given. Results go to ArtSource\3d Models\<Name>\Tripo\<task id>\ (task.json and every output file),
    which feeds the existing prop_stage1.py / prop_stage2.py game-ready pass. Tripo keeps outputs for 7 days only.

.EXAMPLE
    .\Tools\AssetGen\Tripo.ps1 balance
.EXAMPLE
    .\Tools\AssetGen\Tripo.ps1 text -Name SantoNino -Prompt "painted plaster Santo Nino statue, red robe, gold crown" -Yes
.EXAMPLE
    .\Tools\AssetGen\Tripo.ps1 image -Name Airpot -Image "C:\refs\airpot.png" -Yes
.EXAMPLE
    .\Tools\AssetGen\Tripo.ps1 lowpoly -Name Airpot -TaskId <id> -FaceLimit 6000 -Quad -Yes
.EXAMPLE
    .\Tools\AssetGen\Tripo.ps1 convert -Name Airpot -TaskId <id> -Format FBX -Yes
.EXAMPLE
    .\Tools\AssetGen\Tripo.ps1 download -Name Airpot -TaskId <id>
#>
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet('balance', 'text', 'image', 'lowpoly', 'convert', 'status', 'download')]
    [string]$Command,
    [string]$Name,
    [string]$Prompt,
    [string]$Negative,
    [string]$Image,
    [string]$TaskId,
    [string]$Model = 'v3.1-20260211',
    [ValidateSet('fast', 'standard', 'detailed', 'extreme')]
    [string]$TextureQuality = 'standard',
    [int]$FaceLimit = 0,
    [switch]$Quad,
    [switch]$SmartLowPoly,
    [ValidateSet('FBX', 'GLTF', 'OBJ', 'USDZ', 'STL', '3MF')]
    [string]$Format = 'FBX',
    [switch]$Yes,
    [switch]$NoWait
)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Base = 'https://openapi.tripo3d.ai/v3'
$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)

function Get-TripoKey {
    if ($env:TRIPO_API_KEY) { return $env:TRIPO_API_KEY.Trim() }
    $f = Join-Path $env:USERPROFILE '.tripo\api_key'
    if (Test-Path $f) { return (Get-Content $f -Raw).Trim() }
    $g = Join-Path $Root 'Saved\Tripo\api_key'          # Saved/ is git-ignored
    if (Test-Path $g) { return (Get-Content $g -Raw).Trim() }
    if (Test-Path "$g.txt") { return (Get-Content "$g.txt" -Raw).Trim() }        # Notepad adds .txt
    throw "No Tripo API key. Set TRIPO_API_KEY, or put the key alone in $f or $g."
}

function Invoke-Tripo([string]$Method, [string]$Path, $Body = $null) {
    $h = @{ Authorization = "Bearer $(Get-TripoKey)" }
    $req = @{ Method = $Method; Uri = "$Base$Path"; Headers = $h }
    if ($null -ne $Body) {
        $req.ContentType = 'application/json'
        $req.Body = [Text.Encoding]::UTF8.GetBytes(($Body | ConvertTo-Json -Depth 6 -Compress))
    }
    try { $r = Invoke-RestMethod @req }
    catch {
        $msg = if ($_.ErrorDetails.Message) { $_.ErrorDetails.Message } else { $_.Exception.Message }
        throw "Tripo $Method $Path failed: $msg"
    }
    if ($r.code -ne 0) { throw "Tripo $Method $Path returned code $($r.code): $($r.message) $($r.suggestion)" }
    return $r.data
}

function Show-Balance {
    $b = Invoke-Tripo GET '/account/balance'
    "Balance: {0} credits (US`${1}), frozen {2}" -f $b.balance, $b.balance_amount, $b.frozen
}

function Confirm-Spend([string]$Path, $Body) {
    if ($Yes) { return $true }
    Write-Host "Not sent (spends credits). Would POST $Path with:"
    Write-Host ($Body | ConvertTo-Json -Depth 6)
    Write-Host (Show-Balance)
    Write-Host "Re-run with -Yes to send it."
    return $false
}

function Wait-Task([string]$Id) {
    $last = -1
    while ($true) {
        $t = Invoke-Tripo GET "/tasks/$Id"
        if ($t.progress -ne $last) { "  {0} {1}%" -f $t.status, $t.progress; $last = $t.progress }
        if ($t.status -in 'success', 'failed', 'cancelled', 'banned', 'expired') { return $t }
        Start-Sleep -Seconds 3
    }
}

function Save-Task($t) {
    if (-not $Name) { $script:Name = 'Tripo_' + (Get-Date -Format 'yyyyMMdd') }
    $dir = Join-Path $Root "ArtSource\3d Models\$Name\Tripo\$($t.task_id)"
    New-Item -ItemType Directory -Force $dir | Out-Null
    $t | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 (Join-Path $dir 'task.json')
    if ($t.status -ne 'success') { throw "Task $($t.task_id) ended $($t.status): $($t.error_code) $($t.error_message)" }
    if ($t.files_expired) { throw "Task $($t.task_id): output files have expired (kept 7 days)." }
    foreach ($p in $t.output.PSObject.Properties) {
        if ($p.Value -is [string] -and $p.Value -match '^https?://') {
            $leaf = [IO.Path]::GetFileName(([Uri]$p.Value).AbsolutePath)
            if (-not $leaf) { $leaf = $p.Name }
            $out = Join-Path $dir $leaf
            Invoke-WebRequest -Uri $p.Value -OutFile $out -UseBasicParsing
            "  saved {0} ({1})" -f $out, $p.Name
        }
    }
    if ($t.credits_consumed) { "  credits used: $($t.credits_consumed)" }
    $dir
}

function Submit([string]$Path, $Body) {
    if (-not (Confirm-Spend $Path $Body)) { return }
    $d = Invoke-Tripo POST $Path $Body
    "Task $($d.task_id) submitted."
    if ($NoWait) { "Fetch it later: .\Tools\AssetGen\Tripo.ps1 download -Name $Name -TaskId $($d.task_id)"; return }
    Save-Task (Wait-Task $d.task_id)
    Show-Balance
}

function Generation-Body([hashtable]$b) {
    $b.model = $Model; $b.texture = $true; $b.pbr = $true; $b.texture_quality = $TextureQuality; $b.auto_size = $true
    if ($FaceLimit -gt 0) { $b.face_limit = $FaceLimit }
    if ($Quad) { $b.quad = $true }
    if ($SmartLowPoly) { $b.smart_low_poly = $true }
    return $b
}

switch ($Command) {
    'balance' { Show-Balance }
    'text' {
        if (-not $Prompt) { throw '-Prompt is required.' }
        $b = Generation-Body @{ prompt = $Prompt }
        if ($Negative) { $b.negative_prompt = $Negative }
        Submit '/generation/text-to-model' $b
    }
    'image' {
        if (-not $Image -or -not (Test-Path $Image)) { throw '-Image must be an existing PNG/JPEG/WebP (20 MB max).' }
        $b = Generation-Body @{ input = '<file token after upload>' }
        if (-not (Confirm-Spend '/generation/image-to-model' $b)) { return }
        # upload is free. .NET's HttpClient does the multipart in-process, so the key never reaches a command line or a
        # process list. (The first version piped the header into curl.exe -H @-; under Windows PowerShell 5.1 the server
        # answered 400 Bad Request to it, 2026-12-06.)
        Add-Type -AssemblyName System.Net.Http
        $path = (Resolve-Path $Image).Path
        $mime = @{ '.png' = 'image/png'; '.jpg' = 'image/jpeg'; '.jpeg' = 'image/jpeg'; '.webp' = 'image/webp' }[[IO.Path]::GetExtension($path).ToLower()]
        $client = New-Object System.Net.Http.HttpClient
        $client.DefaultRequestHeaders.Authorization = New-Object System.Net.Http.Headers.AuthenticationHeaderValue('Bearer', (Get-TripoKey))
        $form = New-Object System.Net.Http.MultipartFormDataContent
        $part = New-Object System.Net.Http.ByteArrayContent(, [IO.File]::ReadAllBytes($path))
        $part.Headers.ContentType = [System.Net.Http.Headers.MediaTypeHeaderValue]::Parse($mime)
        $form.Add($part, 'file', [IO.Path]::GetFileName($path))
        $json = $client.PostAsync("$Base/files", $form).Result.Content.ReadAsStringAsync().Result
        $client.Dispose()
        $u = $json | ConvertFrom-Json
        if ($u.code -ne 0) { throw "Upload failed: $json" }
        "Uploaded, token $($u.data.file_token)"
        $b.input = $u.data.file_token
        $script:Yes = $true
        Submit '/generation/image-to-model' $b
    }
    'lowpoly' {
        if (-not $TaskId) { throw '-TaskId (the generation task) is required.' }
        $b = @{ input = $TaskId; model = 'v3.0'; smart_uv = $true; bake = $true }
        if ($FaceLimit -gt 0) { $b.face_limit = $FaceLimit }
        if ($Quad) { $b.quad = $true }
        Submit '/mesh/decimate' $b
    }
    'convert' {
        if (-not $TaskId) { throw '-TaskId is required.' }
        $b = @{ input = $TaskId; format = $Format; texture_format = 'PNG'; texture_size = 2048; pivot_to_center_bottom = $true }
        if ($Format -eq 'FBX') { $b.fbx_preset = 'blender' }
        Submit '/models/convert' $b
    }
    'status' {
        if (-not $TaskId) { throw '-TaskId is required.' }
        Invoke-Tripo GET "/tasks/$TaskId" | ConvertTo-Json -Depth 8
    }
    'download' {
        if (-not $TaskId) { throw '-TaskId is required.' }
        Save-Task (Wait-Task $TaskId)
    }
}
