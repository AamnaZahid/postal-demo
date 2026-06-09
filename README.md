# Cleverways Postal API Demo

Presentable demo for sending and receiving email through your local Postal server.

## Architecture (Render + ngrok)

```
Browser  -->  Render (demo UI + webhooks)  --ngrok-->  Local Postal (WSL/Docker)
                     ^
                     |
              Postal webhooks POST here
```

| Component | Where it runs | URL |
|-----------|---------------|-----|
| **Demo app** | Render (free) | `https://postal-demo.onrender.com` |
| **Postal API** | Your laptop (WSL) | `https://xxxx.ngrok-free.app` via ngrok |
| **Webhooks** | Render receives | `https://postal-demo.onrender.com/webhook/postal` |

---

## Part 1 — Deploy demo to Render

### 1. Push to GitHub

```powershell
cd C:\Users\PMLS\Documents\Cleverways\postal-demo
git init
git add .
git commit -m "Postal API demo for Render"
# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USER/postal-demo.git
git push -u origin main
```

### 2. Create Render service

1. Go to [render.com](https://render.com) → sign up (free)
2. **New → Web Service** → connect your GitHub repo
3. Settings:
   - **Runtime:** Python 3
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 60`
   - **Plan:** Free

   Or use **New → Blueprint** and import `render.yaml`.

### 3. Set environment variables on Render

| Key | Value |
|-----|-------|
| `POSTAL_API_KEY` | Your Postal server API key |
| `POSTAL_API_URL` | ngrok URL (set in Part 2) |
| `POSTAL_FROM` | `Cleverways Demo <noreply@postal.local>` |

Do **not** commit `.env` — it is in `.gitignore`.

### 4. Deploy

Render builds and gives you a URL like `https://postal-demo-xxxx.onrender.com`.

---

## Part 2 — Expose local Postal with ngrok

Render cannot reach `postal.local` on your laptop. ngrok creates a public tunnel.

### 1. Install ngrok

1. Download: [ngrok.com/download](https://ngrok.com/download)
2. Sign up and get your authtoken
3. Run once:

```powershell
ngrok config add-authtoken YOUR_NGROK_TOKEN
```

### 2. Start Postal (WSL)

```bash
sudo postal status   # must be running
```

Confirm http://postal.local:5000 works in your browser.

### 3. Start ngrok tunnel

**Windows (PowerShell):**

```powershell
cd C:\Users\PMLS\Documents\Cleverways\postal-demo
.\start-ngrok-postal.ps1
```

**WSL:**

```bash
chmod +x start-ngrok-postal.sh
./start-ngrok-postal.sh
```

Copy the **https** URL, e.g. `https://abc123.ngrok-free.app`

### 4. Update Render env

Render Dashboard → **postal-demo** → **Environment**:

```
POSTAL_API_URL=https://abc123.ngrok-free.app
```

Save. Render redeploys (~1 min).

### 5. Test

Open your Render URL → **Send** tab → send a test email. Status should show **API key OK**.

> **Note:** Free ngrok URLs change every restart. Update `POSTAL_API_URL` on Render each time you restart ngrok.

---

## Part 3 — Webhooks (receive)

In Postal UI → **Mail Server → Webhooks → Add**:

```
https://YOUR-APP.onrender.com/webhook/postal
```

Use your **Render** URL, not ngrok. Postal (local) calls out to Render over the internet.

For demos without inbound mail, use **Inbox → Simulate inbound webhook** in the UI.

---

## Local-only mode (no Render)

```powershell
cd C:\Users\PMLS\Documents\Cleverways\postal-demo
copy .env.example .env
# edit .env with POSTAL_API_KEY
.\start-demo.ps1
```

Open http://localhost:8080

---

## API endpoints

| Action | Postal endpoint |
|--------|-----------------|
| Send | `POST /api/v1/send/message` |
| Track | `POST /api/v1/messages/message` |
| Receive | Webhook `POST /webhook/postal` |

## Demo script

1. Show Render URL (public demo)
2. **Send** → JSON with `message_id`
3. **Track** → delivery status
4. **Inbox** → simulate or show real webhook
5. Postal UI → **Messages** → deliveries (Hard Fail on local Gmail is expected)
