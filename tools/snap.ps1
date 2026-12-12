param(
    [string]$Svg,
    [int]$W,
    [int]$H,
    [string]$Out
)

# Renders one generated asset to a still. The SVGs on this profile animate their
# reveals with SMIL, and a headless screenshot lands at t=0, so the state has to
# be forced first:
#
#   one-shot reveals  -> begin=0s, dur=0.01s  (lands on the finished state)
#   indefinite loops  -> begin=indefinite     (never starts; the static
#                                              attribute is what the still shows)
#
# Without the second rule a looping scan band renders at a random phase of its
# 10 ms cycle and draws a bar straight through the wordmark.
#
# Output goes to scratch/ so a render can never dirty the tree.

$root = Split-Path -Parent $PSScriptRoot
$dir = Join-Path $root 'scratch'
New-Item -ItemType Directory -Force -Path $dir | Out-Null

$brave = 'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'

$s = [System.IO.File]::ReadAllText((Resolve-Path (Join-Path $root $Svg)).Path)

$loop = [regex]::new('<animate\b[^>]*repeatCount="indefinite"[^>]*/>')
$s = $loop.Replace($s, {
    param($m)
    $tag = $m.Value
    $tag = [regex]::Replace($tag, 'begin="[^"]*"', 'begin="indefinite"')
    $tag = [regex]::Replace($tag, 'repeatCount="indefinite"', 'repeatCount="1"')
    return $tag
})

$s = [regex]::Replace($s, 'begin="[\d.]+s"', 'begin="0s"')
$s = [regex]::Replace($s, 'dur="[\d.]+s"', 'dur="0.01s"')

$svgPath = Join-Path $dir "$Out.svg"
[System.IO.File]::WriteAllText($svgPath, $s, [System.Text.UTF8Encoding]::new($false))

$htmlPath = Join-Path $dir "$Out.html"
$html = "<!doctype html><html><head><meta charset=`"utf-8`"><style>html,body{margin:0;padding:0;background:#000}img{display:block;width:${W}px}</style></head><body><img src=`"$Out.svg`"></body></html>"
[System.IO.File]::WriteAllText($htmlPath, $html, [System.Text.UTF8Encoding]::new($false))

& $brave --headless=new --disable-gpu --no-sandbox --hide-scrollbars `
    --force-device-scale-factor=2 --window-size="$($W+16),$H" `
    --virtual-time-budget=2500 --screenshot="$(Join-Path $dir "$Out.png")" `
    ("file:///" + $htmlPath.Replace('\', '/')) 2>&1 | Out-Null

Write-Output (Join-Path $dir "$Out.png")
