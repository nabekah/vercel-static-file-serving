---
name: vercel-static-file-serving
description: "Fix Vercel deployments showing raw JavaScript instead of HTML. Use when static files aren't being served correctly, the frontend displays code instead of a rendered page, or after deploying a monolithic Node.js + React app to Vercel. Includes scripts to migrate static files and update configuration."
---

# Vercel Static File Serving

## Overview

When deploying a monolithic Node.js + React application to Vercel, the static frontend files must be served from Vercel's `public/` directory at the root level. If they're located in `dist/public/` or if the API handler intercepts all requests, Vercel serves raw JavaScript instead of the rendered HTML page.

This skill provides a workflow to diagnose and fix this issue by:
1. Understanding the folder structure problem
2. Migrating static files to the correct location
3. Updating Vercel configuration to prevent route conflicts
4. Deploying the fix

## Quick Start: The Three-Step Fix

**Problem:** Vercel shows raw JavaScript instead of HTML login page.

**Solution:**

```bash
# Step 1: Copy built frontend files to public/ directory
bash /home/ubuntu/skills/vercel-static-file-serving/scripts/fix_static_files.sh

# Step 2: Update vercel.json to remove conflicting rewrites
python /home/ubuntu/skills/vercel-static-file-serving/scripts/fix_vercel_config.py

# Step 3: Commit and push to trigger Vercel redeploy
git add public/ vercel.json
git commit -m "fix: use Vercel's public directory for static files"
git push
```

## Understanding the Problem

### Why Raw JavaScript is Served

Vercel's routing priority is:
1. Serve files from `public/` directory (automatic)
2. Apply rewrites from `vercel.json`
3. Route to serverless functions

**The issue occurs when:**
- Built frontend files are in `dist/public/` instead of `public/`
- `vercel.json` has a catch-all rewrite (`/:path*` → `/index.html`)
- The API handler (`api/[[...path]].ts`) tries to serve static files from a path that doesn't exist in the serverless environment

**Result:** Vercel routes requests to the API handler, which can't find the files and returns raw JavaScript.

### Folder Structure Comparison

**❌ Broken Structure:**
```
project/
├── api/[[...path]].ts
├── dist/public/index.html    ← Files here aren't served by Vercel
├── vercel.json               ← Has catch-all rewrite
└── package.json
```

**✅ Correct Structure:**
```
project/
├── api/[[...path]].ts
├── public/index.html         ← Vercel automatically serves these
├── vercel.json               ← Only has /api rewrite
└── package.json
```

See `references/folder_structure_guide.md` for detailed explanation.

## Step-by-Step Workflow

### Step 1: Migrate Static Files

Use the provided bash script to copy files from `dist/public/` to `public/`:

```bash
bash /home/ubuntu/skills/vercel-static-file-serving/scripts/fix_static_files.sh /path/to/project
```

**What it does:**
- Checks that `dist/public/` exists (requires `pnpm build` to have run)
- Removes any existing `public/` directory
- Copies all files from `dist/public/` to `public/`
- Verifies `public/index.html` exists

**Output:**
```
[Vercel Static Fix] Starting static file migration...
[Vercel Static Fix] ✓ Successfully copied static files to public/
[Vercel Static Fix] ✓ Files ready for Vercel deployment
```

### Step 2: Update Vercel Configuration

Use the provided Python script to fix `vercel.json`:

```bash
python /home/ubuntu/skills/vercel-static-file-serving/scripts/fix_vercel_config.py /path/to/project
```

**What it does:**
- Reads `vercel.json`
- Removes the catch-all rewrite (`/:path*` → `/index.html`)
- Keeps the API rewrite (`/api/:path*` → `/api/[[...path]]`)
- Preserves all header configurations
- Writes the corrected config back

**Critical:** The catch-all rewrite must be removed. It conflicts with Vercel's automatic static file serving.

**Before:**
```json
"rewrites": [
  { "source": "/api/:path*", "destination": "/api/[[...path]]" },
  { "source": "/:path*", "destination": "/index.html" }  ← Remove this
]
```

**After:**
```json
"rewrites": [
  { "source": "/api/:path*", "destination": "/api/[[...path]]" }
]
```

### Step 3: Commit and Deploy

```bash
# Stage changes
git add public/ vercel.json

# Commit
git commit -m "fix: use Vercel's public directory for static files"

# Push to GitHub (triggers Vercel redeploy)
git push
```

Vercel will automatically redeploy when it detects the push. The deployment should now:
1. Serve `public/index.html` for the root path
2. Serve static assets from `public/assets/`
3. Route `/api/*` requests to the serverless function

## Verification

After deployment completes:

1. **Check the URL** - Visit your Vercel deployment URL
2. **Inspect the page** - Should see rendered HTML, not raw JavaScript
3. **Check browser console** - No 404 errors for static assets
4. **Test API routes** - Verify `/api/trpc` and other endpoints work

## Reference Materials

### Configuration Reference
See `references/vercel_json_reference.md` for:
- Complete `vercel.json` configuration
- Explanation of each section
- Common mistakes and how to avoid them
- Environment variable setup

### Folder Structure Guide
See `references/folder_structure_guide.md` for:
- Why the folder structure matters
- How Vercel routes requests
- Differences between local dev and production
- Deployment checklist

### Templates
Use `templates/vercel.json.template` as a starting point for a new `vercel.json` if needed.

## Troubleshooting

### Static files still not serving

1. **Verify `public/` directory exists:**
   ```bash
   ls -la public/index.html
   ```

2. **Check Vercel deployment logs:**
   - Visit Vercel dashboard
   - Check "Deployments" tab
   - Look for build errors or warnings

3. **Verify `vercel.json` syntax:**
   ```bash
   cat vercel.json | jq .
   ```

4. **Ensure no conflicting rewrites:**
   - The catch-all rewrite must be removed
   - Only `/api/:path*` should remain

### API routes not working

1. **Check `api/[[...path]].ts` exists** and exports a default handler
2. **Verify environment variables** are set in Vercel project settings
3. **Check Vercel function logs** for runtime errors

### Deployment stuck or slow

1. **Check git history** - Ensure all changes are committed
2. **Verify file size** - Large `public/` directories can slow deployment
3. **Check Vercel build queue** - May be processing other deployments

## Advanced: Manual Configuration

If the scripts don't work for your setup, you can manually:

1. **Copy files:**
   ```bash
   cp -r dist/public public
   ```

2. **Edit `vercel.json`:**
   - Use `templates/vercel.json.template` as a reference
   - Remove any catch-all rewrites
   - Keep only `/api` rewrite

3. **Commit and push:**
   ```bash
   git add public/ vercel.json
   git commit -m "fix: static file serving"
   git push
   ```

## When to Use This Skill

Use this skill when:
- ✅ Vercel shows raw JavaScript instead of HTML
- ✅ Frontend displays code instead of a rendered page
- ✅ Static assets (CSS, JS) return 404 errors
- ✅ Deploying a monolithic Node.js + React app to Vercel
- ✅ After moving from local development to Vercel production

Do NOT use this skill for:
- ❌ Separate frontend and backend deployments (use different services)
- ❌ Static-only sites (use Vercel's static hosting directly)
- ❌ Issues unrelated to static file serving

## Related Concepts

- **Vercel Rewrites:** Route requests to different destinations
- **Vercel Headers:** Set HTTP headers for caching and security
- **Serverless Functions:** `api/[[...path]].ts` handles dynamic requests
- **Static File Serving:** Automatic for files in `public/` directory
- **Build Output:** `dist/` is intermediate; `public/` is what Vercel uses
