param(
    [string]$Svg,
    [int]$W,
    [int]$H,
    [string]$Out
)

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$brave = 'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'

$s = [System.IO.File]::ReadAllText((Resolve-Path (Join-Path $root $Svg)).Path)
# Freeze every SMIL animation at its opened state so the still shows the
# layout the reader gets after the reveal finishes.
$s = [regex]::Replace($s, 'begin="[\d.]+s"', 'begin="0s"')
$s = [regex]::Replace($s, 'dur="[\d.]+s"', 'dur="0.01s"')

$svgPath = Join-Path $root "q-$Out.svg"
[System.IO.File]::WriteAllText($svgPath, $s, [System.Text.UTF8Encoding]::new($false))

$htmlPath = Join-Path $root "q-$Out.html"
$html = "<!doctype html><html><head><meta charset=`"utf-8`"><style>html,body{margin:0;padding:0;background:#000}img{display:block;width:${W}px}</style></head><body><img src=`"q-$Out.svg`"></body></html>"
[System.IO.File]::WriteAllText($htmlPath, $html, [System.Text.UTF8Encoding]::new($false))

& $brave --headless=new --disable-gpu --no-sandbox --hide-scrollbars `
    --force-device-scale-factor=2 --window-size="$($W+16),$H" `
    --virtual-time-budget=2500 --screenshot="$(Join-Path $root "q-$Out.png")" `
    ("file:///" + $htmlPath.Replace('\', '/')) 2>&1 | Out-Null

Write-Output "q-$Out.png"
