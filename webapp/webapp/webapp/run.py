#!/usr/bin/env python3
"""
run.py - Simple script to start the BungeeAI web server.

Usage:
    python webapp/run.py
    python webapp/run.py --port 8080 --host 0.0.0.0
"""
import argparse
import uvicorn

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="BungeeAI Web Server")
    p.add_argument("--host", default="127.0.0.1", help="Host to bind to")
    p.add_argument("--port", type=int, default=8000, help="Port to listen on")
    p.add_argument("--reload", action="store_true", default=True,
                   help="Auto-reload on code changes")
    args = p.parse_args()

    print("=" * 50)
    print("  BungeeAI Web Server")
    print("=" * 50)
    print("  URL : http://{}:{}".format(args.host, args.port))
    print("  API : http://{}:{}/docs".format(args.host, args.port))
    print("=" * 50)

    uvicorn.run(
        "webapp.api:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )
