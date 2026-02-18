#!/bin/bash
# Fix Vercel static file serving by copying dist/public to public directory
# This script resolves the issue where raw JavaScript is served instead of HTML

set -e

PROJECT_ROOT="${1:-.}"

echo "[Vercel Static Fix] Starting static file migration..."
echo "[Vercel Static Fix] Project root: $PROJECT_ROOT"

# Check if dist/public exists
if [ ! -d "$PROJECT_ROOT/dist/public" ]; then
    echo "[Vercel Static Fix] ERROR: dist/public directory not found"
    echo "[Vercel Static Fix] Make sure you have run 'pnpm build' first"
    exit 1
fi

# Remove existing public directory if it exists
if [ -d "$PROJECT_ROOT/public" ]; then
    echo "[Vercel Static Fix] Removing existing public directory..."
    rm -rf "$PROJECT_ROOT/public"
fi

# Copy dist/public to public
echo "[Vercel Static Fix] Copying dist/public to public..."
cp -r "$PROJECT_ROOT/dist/public" "$PROJECT_ROOT/public"

# Verify the copy was successful
if [ ! -f "$PROJECT_ROOT/public/index.html" ]; then
    echo "[Vercel Static Fix] ERROR: index.html not found in public directory after copy"
    exit 1
fi

echo "[Vercel Static Fix] ✓ Successfully copied static files to public/"
echo "[Vercel Static Fix] ✓ Files ready for Vercel deployment"
echo ""
echo "Next steps:"
echo "1. Commit the public/ directory: git add public/ && git commit -m 'chore: add static files for Vercel'"
echo "2. Push to GitHub: git push"
echo "3. Vercel will automatically redeploy with the new static files"
