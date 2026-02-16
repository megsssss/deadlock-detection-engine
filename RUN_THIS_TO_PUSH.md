# Automated GitHub Push Scripts

Two easy scripts to push your project to GitHub automatically!

## 🚀 Quick Start (Choose One)

### Option 1: PowerShell Script (Recommended)
```powershell
cd c:\Users\user\Downloads\deadlock
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.\push-to-github.ps1
```

### Option 2: Batch Script (Classic)
```cmd
cd c:\Users\user\Downloads\deadlock
push-to-github.bat
```

## 📋 What You'll Need

Before running, prepare:

1. **GitHub Account**: Sign up at https://github.com if needed

2. **Personal Access Token**:
   - Go to: https://github.com/settings/tokens
   - Click "Generate new token (classic)"
   - Name: "Deadlock Engine Push"
   - Scope: Check "repo"
   - Click "Generate"
   - **Copy the token** (shown only once!)

## ⚙️ What the Script Does

1. ✅ Checks for git installation
2. ✅ Asks for your GitHub username
3. ✅ Asks for your Personal Access Token
4. ✅ Creates repository on GitHub
5. ✅ Configures git remote
6. ✅ Pushes all files to GitHub
7. ✅ Opens the repository in browser

## 🎯 Step-by-Step

### For PowerShell:

```powershell
# 1. Open PowerShell
# 2. Run:
cd c:\Users\user\Downloads\deadlock
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.\push-to-github.ps1

# 3. Enter your GitHub username when prompted
# 4. Generate and paste your Personal Access Token
# 5. Follow the link to create repository (or it does it for you)
# 6. Wait for push to complete
```

### For Batch:

```cmd
# 1. Press Windows + R
# 2. Type: cmd
# 3. Run:
cd c:\Users\user\Downloads\deadlock
push-to-github.bat

# 4. Follow prompts
# 5. Paste credentials when asked
```

## ✅ Verify Success

After running:
1. Browser opens to your new repository
2. You see all 18 files
3. Repository is PUBLIC
4. URL: `https://github.com/YOUR_USERNAME/deadlock-detection-engine`

## ❓ Troubleshooting

### "Git not found"
- Install git: https://git-scm.com/download/win

### "Access denied" or "Authentication failed"
- Token might be wrong - generate a new one
- Make sure token has "repo" scope

### Script won't run
- PowerShell: Try setting execution policy with admin rights
- Batch: Make sure you're in the right directory

### "Repository already exists"
- Either the repo was created, or you need to delete it first
- Go to GitHub settings and delete it, then try again

## 🔐 Security Note

The scripts:
- Only use credentials to create remote URL
- Credentials are not saved after script completes
- Token is only used for this one push
- You can delete/revoke the token after pushing

## 📚 Manual If Scripts Fail

If scripts don't work, you can do it manually:

```powershell
# 1. Create repo on GitHub manually at github.com/new

# 2. Then run:
cd c:\Users\user\Downloads\deadlock

git remote add origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/deadlock-detection-engine.git

git push -u origin master

# Replace YOUR_USERNAME and YOUR_TOKEN
```

## 🎉 After Success

Your project is now PUBLIC on GitHub!

Next steps:
1. Share the URL: `https://github.com/YOUR_USERNAME/deadlock-detection-engine`
2. Add topics (GitHub page): deadlock, python, algorithms, operating-systems
3. Look for "Stars" from other developers!

---

**Happy pushing! 🚀**
