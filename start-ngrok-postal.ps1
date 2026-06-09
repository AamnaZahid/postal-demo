# Expose local Postal (port 5000) to the internet for Render to call.
# Requires ngrok: https://ngrok.com/download — then: ngrok config add-authtoken YOUR_TOKEN

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "Starting ngrok tunnel -> local Postal (127.0.0.1:5000)" -ForegroundColor Cyan
Write-Host ""
Write-Host "After ngrok starts:" -ForegroundColor Yellow
Write-Host "  1. Copy the https://....ngrok-free.app URL"
Write-Host "  2. Render Dashboard -> postal-demo -> Environment"
Write-Host "     POSTAL_API_URL = https://YOUR-NGROK-URL  (no trailing slash)"
Write-Host "  3. Save — Render redeploys automatically"
Write-Host ""
Write-Host "Webhook in Postal UI (uses Render, not ngrok):" -ForegroundColor Yellow
Write-Host "  https://YOUR-APP.onrender.com/webhook/postal"
Write-Host ""

ngrok http 127.0.0.1:5000 --host-header=postal.local
