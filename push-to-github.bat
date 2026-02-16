@echo off
REM Simple batch script to push to GitHub
REM Usage: Run this file and follow prompts

setlocal enabledelayedexpansion

cls
echo.
echo ====================================================================
echo        GITHUB PUSH - Deadlock Detection Engine
echo ====================================================================
echo.

cd /d c:\Users\user\Downloads\deadlock

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git is not installed
    echo Download from: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo Step 1: Enter Your GitHub Username
echo.
set /p username="GitHub username: "

if "!username!"=="" (
    echo ERROR: Username cannot be empty
    pause
    exit /b 1
)

echo.
echo Step 2: Create Personal Access Token
echo.
echo Instructions:
echo 1. Go to: https://github.com/settings/tokens
echo 2. Click 'Generate new token (classic)'
echo 3. Name: 'Deadlock Engine Push'
echo 4. Scope: Check 'repo'
echo 5. Generate and copy the token
echo.
set /p token="Paste your Personal Access Token: "

if "!token!"=="" (
    echo ERROR: Token cannot be empty
    pause
    exit /b 1
)

set repoName=deadlock-detection-engine
set repoUrl=https://github.com/!username!/!repoName!.git

echo.
echo Step 3: Create Repository on GitHub
echo.
echo Opening browser to create new repository...
echo.
start https://github.com/new
echo.
echo Please:
echo - Name: !repoName!
echo - Description: Deadlock Detection Engine for Multithreaded Systems
echo - Visibility: PUBLIC
echo - Don't initialize with files
echo.
pause

echo Step 4: Configure and Push
echo.

REM Remove existing remote if it exists
git remote remove origin 2>nul

REM Add remote with credentials
set credUrl=https://!username!:!token!@github.com/!username!/!repoName!.git
git remote add origin !credUrl!

echo Pushing to GitHub...
git push -u origin master

if errorlevel 1 (
    echo.
    echo ERROR: Push failed. Check credentials and try again.
    pause
    exit /b 1
)

echo.
echo ====================================================================
echo                    SUCCESS! Your project is on GitHub!
echo ====================================================================
echo.
echo Repository: !repoUrl!
echo.
start !repoUrl!

pause
