#!/usr/bin/env bash
# Run inside WSL if Postal is only reachable there.
# Requires: ngrok config add-authtoken YOUR_TOKEN

set -euo pipefail

echo ""
echo "Starting ngrok tunnel -> local Postal (127.0.0.1:5000)"
echo ""
echo "After ngrok starts:"
echo "  1. Copy the https://....ngrok-free.app URL"
echo "  2. Render Dashboard -> postal-demo -> Environment"
echo "     POSTAL_API_URL = https://YOUR-NGROK-URL"
echo "  3. Postal webhook -> https://YOUR-APP.onrender.com/webhook/postal"
echo ""

exec ngrok http 127.0.0.1:5000 --host-header=postal.local
