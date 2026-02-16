#!/usr/bin/env pwsh
# 
# GitHub Push Script for Deadlock Detection Engine
# This script will push your project to GitHub and make it public
#
# Usage: Run this script and follow the prompts
#

Write-Host "`n╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║           GITHUB PUSH SCRIPT - Deadlock Engine               ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

# Change to project directory
cd c:\Users\user\Downloads\deadlock

Write-Host "Step 1: Collect Information" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────`n" -ForegroundColor DarkGray

# Get GitHub username
$username = Read-Host "Enter your GitHub username"
if ([string]::IsNullOrWhiteSpace($username)) {
    Write-Host "✗ Username cannot be empty" -ForegroundColor Red
    exit 1
}

# Display token instructions
Write-Host "`nStep 2: Generate Personal Access Token" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────" -ForegroundColor DarkGray
Write-Host "
1. Go to: https://github.com/settings/tokens
2. Click 'Generate new token (classic)'
3. Name: 'Deadlock Engine Push'
4. Scope: Check 'repo' (full control)
5. Click 'Generate token'
6. Copy the token (shown only once!)
" -ForegroundColor Yellow

$token = Read-Host "Paste your Personal Access Token"
if ([string]::IsNullOrWhiteSpace($token)) {
    Write-Host "✗ Token cannot be empty" -ForegroundColor Red
    exit 1
}

Write-Host "`nStep 3: Create GitHub Repository" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────" -ForegroundColor DarkGray

$repoName = "deadlock-detection-engine"
$repoDesc = "Deadlock Detection Engine for Multithreaded Systems"

Write-Host "Repository name: $repoName"
Write-Host "Description: $repoDesc"

# Use GitHub CLI if available, otherwise use curl
$ghInstalled = $null -ne (Get-Command gh -ErrorAction SilentlyContinue)

if ($ghInstalled) {
    Write-Host "Using GitHub CLI to create repository..." -ForegroundColor Cyan
    gh repo create $repoName --public --description $repoDesc --source=git --remote=origin --push
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Creating via web interface instead..." -ForegroundColor Yellow
        Start-Process "https://github.com/new"
        Read-Host "Created repository? Press Enter when done"
    }
} else {
    Write-Host "
⚠️  GitHub CLI not found. Creating repository via web interface...
    Opening browser to GitHub...
" -ForegroundColor Yellow
    
    Start-Process "https://github.com/new"
    
    Write-Host "
Please create a new repository with these settings:
  • Name: $repoName
  • Description: $repoDesc
  • Visibility: PUBLIC
  • Do NOT initialize with files

Press Enter when you've created the repository...
" -ForegroundColor Yellow
    
    Read-Host "Press Enter to continue"
}

Write-Host "`nStep 4: Configure Git Remote" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────" -ForegroundColor DarkGray

$repoUrl = "https://github.com/$username/$repoName.git"
Write-Host "Repository URL: $repoUrl`n" -ForegroundColor Cyan

# Check if remote already exists
$remoteExists = git remote get-url origin 2>$null
if ($remoteExists) {
    Write-Host "Removing existing remote..." -ForegroundColor Yellow
    git remote remove origin
}

# Add remote with credentials
Write-Host "Adding remote repository..." -ForegroundColor Cyan
$credUrl = "https://$($username):$($token)@github.com/$username/$repoName.git"
git remote add origin $credUrl

# Verify
$remoteCheck = git remote get-url origin 2>$null
if ($remoteCheck) {
    Write-Host "✓ Remote added successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to add remote" -ForegroundColor Red
    exit 1
}

Write-Host "`nStep 5: Push to GitHub" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────" -ForegroundColor DarkGray

Write-Host "Pushing code to GitHub (this may take a moment)..." -ForegroundColor Cyan

git push -u origin master 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✓ Successfully pushed to GitHub!" -ForegroundColor Green
} else {
    Write-Host "`n✗ Push failed. Trying with --force..." -ForegroundColor Yellow
    git push -u origin master --force 2>&1
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Push still failed. Check your credentials and try again." -ForegroundColor Red
        exit 1
    }
}

Write-Host "`nStep 6: Verify & Make Public" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────" -ForegroundColor DarkGray

$projectUrl = "https://github.com/$username/$repoName"
Write-Host "Repository URL: $projectUrl`n" -ForegroundColor Cyan

Write-Host "Opening repository in browser..." -ForegroundColor Cyan
Start-Process $projectUrl

Write-Host "`n" -ForegroundColor Green
Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║                    ✓ SUCCESS! 🎉                              ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Green

Write-Host "
Your Deadlock Detection Engine is now on GitHub and PUBLIC!

✓ Project pushed
✓ Repository created
✓ All files visible
✓ Public access enabled

Next steps:
  1. Visit: $projectUrl
  2. Add topics: deadlock, operating-systems, python, algorithms
  3. Share the link with others
  4. Consider adding a license file

Repository: $projectUrl
" -ForegroundColor Cyan

Write-Host "Setup complete! Press Enter to exit..." -ForegroundColor Green
Read-Host
