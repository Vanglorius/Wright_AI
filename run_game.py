#!/usr/bin/env python3
"""Pancake House 3D — launch script.

Run with:  python run_game.py

Opens the 3D browser-based fighting game in your default web browser.
A lightweight local HTTP server is started so Three.js can load properly.
Press Ctrl+C in the terminal to stop the server when you're done playing.
"""

import http.server
import os
import sys
import threading
import webbrowser

PORT = 8742
GAME_FILE = "pancake_house/pancake_house_3d.html"


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)

    if not os.path.isfile(GAME_FILE):
        print(f"Error: {GAME_FILE} not found.")
        sys.exit(1)

    handler = http.server.SimpleHTTPRequestHandler
    # Suppress per-request log spam
    handler.log_message = lambda *_args: None

    httpd = http.server.HTTPServer(("127.0.0.1", PORT), handler)

    url = f"http://127.0.0.1:{PORT}/{GAME_FILE}"
    print(f"Starting Pancake House 3D...")
    print(f"Server running at {url}")
    print("Press Ctrl+C to stop.\n")

    # Open the browser after a tiny delay so the server is ready
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        httpd.server_close()


if __name__ == "__main__":
    main()
