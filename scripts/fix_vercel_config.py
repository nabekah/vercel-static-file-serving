#!/usr/bin/env python3
"""
Fix Vercel configuration for proper static file serving.
Removes conflicting rewrites that cause the API handler to intercept all requests.
"""

import json
import sys
from pathlib import Path


def fix_vercel_json(project_root="."):
    """Update vercel.json to properly serve static files."""
    
    vercel_json_path = Path(project_root) / "vercel.json"
    
    if not vercel_json_path.exists():
        print(f"[Vercel Config] ERROR: vercel.json not found at {vercel_json_path}")
        return False
    
    print(f"[Vercel Config] Reading vercel.json...")
    with open(vercel_json_path, "r") as f:
        config = json.load(f)
    
    # Remove the catch-all rewrite that conflicts with static file serving
    if "rewrites" in config:
        original_rewrites = config["rewrites"]
        # Keep only the /api rewrite, remove the catch-all rewrite
        config["rewrites"] = [
            r for r in original_rewrites 
            if r.get("source") != "/:path*"
        ]
        
        if len(config["rewrites"]) < len(original_rewrites):
            print("[Vercel Config] ✓ Removed conflicting catch-all rewrite")
        else:
            print("[Vercel Config] No conflicting rewrites found")
    
    # Ensure proper headers are set for caching
    if "headers" not in config:
        config["headers"] = []
    
    # Write updated config
    print(f"[Vercel Config] Writing updated vercel.json...")
    with open(vercel_json_path, "w") as f:
        json.dump(config, f, indent=2)
    
    print("[Vercel Config] ✓ Successfully updated vercel.json")
    return True


if __name__ == "__main__":
    project_root = sys.argv[1] if len(sys.argv) > 1 else "."
    success = fix_vercel_json(project_root)
    sys.exit(0 if success else 1)
