# Vercel.json Configuration Reference

## Correct Configuration for Static + API

This is the minimal `vercel.json` configuration that works correctly with static files and API routes:

```json
{
  "version": 2,
  "buildCommand": "pnpm build",
  "devCommand": "pnpm dev",
  "installCommand": "pnpm install --frozen-lockfile",
  "framework": "vite",
  "functions": {
    "api/[[...path]].ts": {
      "maxDuration": 60,
      "memory": 1024
    }
  },
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "/api/[[...path]]"
    }
  ],
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {
          "key": "X-Content-Type-Options",
          "value": "nosniff"
        },
        {
          "key": "Cache-Control",
          "value": "public, max-age=0, s-maxage=86400, stale-while-revalidate"
        }
      ]
    },
    {
      "source": "/assets/:path*",
      "headers": [
        {
          "key": "Cache-Control",
          "value": "public, max-age=31536000, immutable"
        }
      ]
    }
  ]
}
```

## Critical: What NOT to Include

❌ **DO NOT include this rewrite:**
```json
{
  "source": "/:path*",
  "destination": "/index.html"
}
```

**Why?** This catch-all rewrite conflicts with Vercel's automatic static file serving. It causes:
- All requests (including static assets) to be routed to your API handler
- The API handler tries to serve `index.html` for every request
- Static files (CSS, JS, images) are served as HTML, causing raw JavaScript output

## How Vercel Routes Requests

1. **Static files** - Vercel automatically serves files from `public/` directory
2. **Rewrites** - Applied after static file check fails
3. **Serverless functions** - API routes handle remaining requests

With the correct config:
- `/` → Served from `public/index.html` (automatic)
- `/assets/app.js` → Served from `public/assets/app.js` (automatic)
- `/api/trpc` → Routed to `api/[[...path]].ts` (rewrite rule)

## Environment Variables

Ensure all required environment variables are set in Vercel project settings:
- `DATABASE_URL`
- `JWT_SECRET`
- `VITE_APP_ID`
- `OAUTH_SERVER_URL`
- etc.

These are injected at build time and runtime.

## Deployment Checklist

- [ ] `public/` directory exists with built frontend files
- [ ] `vercel.json` has only `/api/:path*` rewrite (no catch-all)
- [ ] `api/[[...path]].ts` exists and exports default handler
- [ ] Environment variables configured in Vercel project
- [ ] `package.json` has correct `buildCommand` and `devCommand`
- [ ] Git push triggers Vercel redeploy
