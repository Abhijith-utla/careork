# 🚀 Push Backend to GitHub

## Quick Commands (Copy & Paste)

```bash
cd "/Users/abhijithutla/projects/AxccessHack "

# 1. Initialize git (if not already done)
git init

# 2. Add remote repository
git remote add origin https://github.com/Abhijith-utla/careork.git

# 3. Add all files (except .env - it's in .gitignore)
git add .

# 4. Commit
git commit -m "Initial commit: CareOrchestrator AI backend"

# 5. Push to GitHub
git branch -M main
git push -u origin main
```

---

## Step-by-Step Guide

### Step 1: Initialize Git Repository

```bash
cd "/Users/abhijithutla/projects/AxccessHack "
git init
```

### Step 2: Add Remote Repository

```bash
git remote add origin https://github.com/Abhijith-utla/careork.git
```

**If you get "remote origin already exists" error:**
```bash
git remote set-url origin https://github.com/Abhijith-utla/careork.git
```

### Step 3: Verify .gitignore is Working

**IMPORTANT:** Make sure `.env` is NOT being tracked:

```bash
git status
```

You should NOT see `.env` in the list. If you do, it means `.gitignore` isn't working.

### Step 4: Add Files

```bash
git add .
```

This adds all files EXCEPT those in `.gitignore` (like `.env`, `.venv`, etc.)

### Step 5: Commit

```bash
git commit -m "Initial commit: CareOrchestrator AI backend with FastAPI and Supabase integration"
```

### Step 6: Set Main Branch

```bash
git branch -M main
```

### Step 7: Push to GitHub

```bash
git push -u origin main
```

**If prompted for credentials:**
- Use a Personal Access Token (not your password)
- Or use GitHub CLI: `gh auth login`

---

## ✅ What Gets Pushed

**Will be pushed:**
- ✅ All Python code (`app/`, `backend/`)
- ✅ `requirements.txt`
- ✅ `README.md` files
- ✅ Documentation (`docs/`)
- ✅ Configuration files (`.env.example`, `vercel.json`)

**Will NOT be pushed (protected by .gitignore):**
- ❌ `.env` (contains your Supabase secrets)
- ❌ `.venv/` (virtual environment)
- ❌ `__pycache__/` (Python cache)
- ❌ `.DS_Store` (macOS files)

---

## 🔒 Security Check

**Before pushing, verify secrets are NOT included:**

```bash
# Check if .env is being tracked (should return nothing)
git ls-files | grep .env

# If it shows .env, remove it:
git rm --cached backend/.env
git commit -m "Remove .env from tracking"
```

---

## 🚨 Troubleshooting

### "remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/Abhijith-utla/careork.git
```

### "Authentication failed"
Use a Personal Access Token:
1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token (classic)
3. Select scopes: `repo` (full control)
4. Copy token
5. Use token as password when pushing

### "Permission denied"
Make sure you have write access to the repository.

### "Updates were rejected"
If the repo has content:
```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

---

## 📝 After Pushing

1. **Verify on GitHub:**
   - Go to https://github.com/Abhijith-utla/careork
   - You should see all your backend files

2. **Add README.md** (if you want):
   - Create a main `README.md` in the root
   - Describe the project

3. **Deploy to Vercel:**
   - Connect GitHub repo to Vercel
   - Set root directory to `backend`
   - Add environment variables (Supabase URL + key)
