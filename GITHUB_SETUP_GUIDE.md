# GitHub Repository Setup Guide

## Step-by-Step Instructions to Create and Push to GitHub

### Option 1: Using GitHub Website (Recommended for Beginners)

#### 1. Create a New Repository on GitHub
1. Go to [GitHub](https://github.com) and sign in
2. Click the **"+"** icon in the top-right corner
3. Select **"New repository"**
4. Fill in the details:
   - **Repository name**: `RISCV_Custom_Instruction`
   - **Description**: "RISC-V RV32I core with custom rotate instruction for efficient bit manipulation"
   - **Visibility**: Choose **Public** (recommended for portfolio) or **Private**
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
5. Click **"Create repository"**

#### 2. Initialize Git in Your Project (PowerShell)
Open PowerShell and navigate to your project directory:

```powershell
cd "C:\Users\hp\Downloads\Addon-picorv32\project_1"
```

Initialize Git repository:
```powershell
git init
```

#### 3. Add All Files to Git
```powershell
git add .
```

#### 4. Create Your First Commit
```powershell
git commit -m "Initial commit: RISC-V core with custom rotate instruction"
```

#### 5. Connect to GitHub Repository
Replace `<your-username>` with your actual GitHub username:

```powershell
git remote add origin https://github.com/<your-username>/RISCV_Custom_Instruction.git
```

For your account (Ad1thh):
```powershell
git remote add origin https://github.com/Ad1thh/RISCV_Custom_Instruction.git
```

#### 6. Push to GitHub
```powershell
git branch -M main
git push -u origin main
```

**Note**: You may be prompted to authenticate with GitHub. Use your GitHub username and a **Personal Access Token** (not your password).

---

### Option 2: Using GitHub CLI (gh)

If you have GitHub CLI installed:

```powershell
cd "C:\Users\hp\Downloads\Addon-picorv32\project_1"
gh repo create RISCV_Custom_Instruction --public --source=. --remote=origin --push
```

---

## Creating a Personal Access Token (if needed)

If Git asks for authentication:

1. Go to GitHub → **Settings** → **Developer settings** → **Personal access tokens** → **Tokens (classic)**
2. Click **"Generate new token (classic)"**
3. Give it a name (e.g., "RISCV Project")
4. Select scopes: Check **"repo"** (full control of private repositories)
5. Click **"Generate token"**
6. **Copy the token** (you won't see it again!)
7. Use this token as your password when Git prompts you

---

## Verifying Your Upload

After pushing, visit:
```
https://github.com/Ad1thh/RISCV_Custom_Instruction
```

You should see:
- ✅ README.md displayed on the main page
- ✅ All your project files
- ✅ Simulation screenshots
- ✅ .gitignore working (build artifacts not uploaded)

---

## Important Notes

⚠️ **Before pushing**, make sure you're in the correct directory:
```powershell
cd "C:\Users\hp\Downloads\Addon-picorv32\project_1"
```

⚠️ **Parent directory rename**: The parent directory is still named `project_1`. After successfully pushing to GitHub, you can rename it manually to `RISCV_Custom_Instruction` for consistency.

⚠️ **Large files**: If you have very large simulation files, Git might reject them. The .gitignore should handle this, but if you encounter issues, you may need to use Git LFS (Large File Storage).

---

## Quick Reference Commands

```powershell
# Check Git status
git status

# View commit history
git log --oneline

# Add more files later
git add .
git commit -m "Your commit message"
git push

# Clone your repo elsewhere
git clone https://github.com/Ad1thh/RISCV_Custom_Instruction.git
```

---

## Troubleshooting

### "Git is not recognized"
Install Git from: https://git-scm.com/download/win

### Authentication Failed
Use a Personal Access Token instead of your password (see section above)

### Large File Errors
Some simulation files might be too large. Check .gitignore or use:
```powershell
git lfs install
git lfs track "*.wdb"
```

---

Good luck with your GitHub repository! 🚀
