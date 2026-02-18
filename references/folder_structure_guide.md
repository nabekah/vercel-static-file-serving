# Vercel Folder Structure Guide

## The Problem: Raw JavaScript Instead of HTML

When deploying a monolithic Node.js + React app to Vercel, you may see raw JavaScript code instead of the rendered HTML page. This happens when:

1. **Static files are in the wrong location** - Vercel looks for static files in the `public/` directory at the root, not in `dist/public/`
2. **API handler intercepts all requests** - The catch-all route `api/[[...path]].ts` matches ALL requests, including static file requests
3. **Path resolution fails in serverless** - The `serveStatic()` function can't find `dist/public/` in Vercel's serverless environment

## Expected Folder Structure for Vercel

```
project-root/
├── api/
│   └── [[...path]].ts          ← Vercel serverless function (handles /api/*)
├── public/                      ← Static files (Vercel serves these automatically)
│   ├── index.html               ← Frontend HTML
│   ├── assets/                  ← Built frontend assets
│   └── service-worker.js        ← Service workers, etc.
├── server/
│   ├── routers.ts               ← tRPC procedures
│   └── _core/
│       └── vite.ts              ← serveStatic function
├── client/
│   ├── src/
│   │   └── main.tsx
│   └── index.html               ← Source template
├── dist/
│   ├── index.js                 ← Built server code
│   └── public/                  ← Intermediate build output (not used by Vercel)
├── vercel.json                  ← Configuration
└── package.json
```

## Key Differences from Local Development

| Aspect | Local Dev | Vercel Production |
|--------|-----------|-------------------|
| Static files served from | `dist/public/` via Express | `public/` directory (automatic) |
| API handler | Handles all routes via Express | Only handles `/api/*` routes |
| Path resolution | Uses `process.cwd()` + relative paths | Serverless environment, limited filesystem |
| Build output | `dist/` folder | Deployed directly to serverless functions |

## Why This Matters

**Vercel's routing priority:**
1. Check `public/` directory for matching files (automatic)
2. Check `routes` in `vercel.json`
3. Route to serverless functions (like `api/[[...path]].ts`)

If static files aren't in `public/`, Vercel skips step 1 and routes the request to your API handler, which then tries to serve the file from `dist/public/` (which doesn't exist in the serverless environment).

## Solution: Use Vercel's `public/` Directory

1. **Copy built files**: `cp -r dist/public public`
2. **Update vercel.json**: Remove catch-all rewrites that conflict with static file serving
3. **Commit and deploy**: Git push triggers Vercel to use the new `public/` directory

This follows Vercel's conventions and ensures static files are served before API routes are evaluated.
