# finish.ps1 - the two things a repo-scoped token cannot do.
#
# Everything else in this repository is already live. These two steps need an
# OAuth grant for the `user` and `workflow` scopes, and a grant is interactive by
# design: the browser opens, you click Authorize, the script continues. That is
# why they are here and not in the commit.
#
#   1. the profile fields (name, bio, site) - needs `user`
#   2. .github/workflows/profile.yml, which refreshes the stats card daily - needs `workflow`
#
#   powershell -ExecutionPolicy Bypass -File tools/finish.ps1

$ErrorActionPreference = 'Stop'

$gh = (Get-Command gh -ErrorAction SilentlyContinue).Source
if (-not $gh) { $gh = 'C:\Program Files\GitHub CLI\gh.exe' }
if (-not $gh) { throw 'gh not found' }

# The device flow authorises whatever GitHub account the browser is signed into,
# but `gh auth refresh` only upgrades the account the CLI is already logged in
# as. When those are two different people the refresh fails with "received
# credentials for X", which reads like a bad password and is not one. Check the
# identity first so the failure names the real problem.
$remote = (git -C (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)) remote get-url origin) -replace '.*[:/]([^/]+)/[^/]+(\.git)?$', '$1'
$active = (& $gh api user --jq .login 2>$null)
if (-not $active) { throw 'gh is not authenticated - run: gh auth login' }
if ($remote -and $active -ne $remote) {
  throw @"
gh is logged in as '$active', but this repository belongs to '$remote'.
The device flow will authorise the account in the browser; the CLI will then
refuse the grant because it is upgrading the wrong account.

Switch first, then run this again:

    gh auth login -h github.com -p https -w -s "repo,read:org,user,workflow,gist"

and sign the browser into '$remote'.
"@
}

Write-Host "authenticated as $active - requesting user + workflow scopes..."
& $gh auth refresh -h github.com -s user -s workflow
if ($LASTEXITCODE -ne 0) {
  throw @"
The grant was refused. This is the stored-account mismatch, not a bad password:
the browser authorised one account while gh is upgrading the one recorded in its
own config. Re-register the account, then run this script again:

    gh auth logout -h github.com
    gh auth login -h github.com -p https -w -s "repo,read:org,user,workflow"

The login asks for the same scopes, so the refresh above becomes a no-op.
"@
}

$fields = @{
  name     = 'kanji'
  bio      = 'windows internals - kernel drivers - emulation - reverse engineering. i take software apart to find out how it works, then build the tool that proves it.'
  blog     = 'https://cyberkanji.pages.dev'
  location = 'UAE'
}

Write-Host 'updating profile fields...'
$json = $fields | ConvertTo-Json -Compress
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) 'profile-fields.json'
[System.IO.File]::WriteAllText($tmp, $json, [System.Text.UTF8Encoding]::new($false))
& $gh api -X PATCH user --input $tmp | Out-Null
Remove-Item $tmp -Force

$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Push-Location $root
try {
  # The workflow lives in tools/ because an OAuth app without `workflow` scope
  # cannot push into .github/workflows. Now that the grant is in hand, it moves
  # to where GitHub looks for it.
  $staged = 'tools/profile.yml'
  $live = '.github/workflows/profile.yml'
  if (Test-Path $staged) {
    Write-Host 'installing the refresh workflow...'
    New-Item -ItemType Directory -Force (Split-Path -Parent $live) | Out-Null
    Copy-Item $staged $live -Force
    git add $live
    git commit -m 'ci: refresh profile assets daily' | Out-Null
    git push
  }
} finally {
  Pop-Location
}

Write-Host 'done: fields set, workflow pushed. first run: gh workflow run profile'
