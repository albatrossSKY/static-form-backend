# 📬 Static Form Backend

A lightweight, self-hosted [FastAPI](https://fastapi.tiangolo.com/) backend that receives form submissions from static sites and forwards them via email. No database, no user accounts — just deploy and point your forms at it.

**Replace paid form providers** (Formspree, Getform, Basin) with a single Docker container you control.

---

## ✨ Features

- **📧 Email forwarding** — Submissions are sent as beautifully formatted HTML emails via SMTP
- **🔑 API key auth** — Secure your endpoint with a simple API key (header or query param)
- **🛡️ Spam protection** — Built-in honeypot field to catch bots without CAPTCHAs
- **⏱️ Rate limiting** — Per-IP rate limiting to prevent abuse
- **🌐 CORS control** — Whitelist only your domains
- **🐳 Docker-ready** — One command to deploy
- **⚡ Async** — Built on FastAPI + aiosmtplib for non-blocking performance
- **📄 Zero config DB** — No database needed, just environment variables

---

## 🚀 Quick Start

### Docker (Recommended)

```bash
# Clone the repo
git clone https://github.com/yourusername/static-form-backend.git
cd static-form-backend

# Configure
cp .env.example .env
# Edit .env with your SMTP credentials and API key

# Run
docker compose up -d
```

Your form backend is now running at `http://localhost:8080`.

### Bare Python

```bash
# Clone and install
git clone https://github.com/yourusername/static-form-backend.git
cd static-form-backend
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your settings

# Run
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## 📋 Configuration

All configuration is done via environment variables in your `.env` file:

| Variable | Required | Default | Description |
|---|---|---|---|
| `API_KEY` | ✅ | — | Secret key to authenticate submissions |
| `ALLOWED_ORIGINS` | ❌ | `*` | Comma-separated CORS origins |
| `SMTP_HOST` | ✅ | — | SMTP server hostname |
| `SMTP_PORT` | ❌ | `587` | SMTP server port |
| `SMTP_USER` | ✅ | — | SMTP username |
| `SMTP_PASSWORD` | ✅ | — | SMTP password |
| `SMTP_USE_TLS` | ❌ | `true` | Use STARTTLS |
| `EMAIL_FROM` | ✅ | — | Sender email address |
| `EMAIL_TO` | ✅ | — | Recipient email address |
| `EMAIL_SUBJECT_PREFIX` | ❌ | `[Contact Form]` | Email subject prefix |
| `RATE_LIMIT` | ❌ | `5/minute` | Rate limit per IP |
| `HONEYPOT_FIELD` | ❌ | `_gotcha` | Honeypot field name |
| `SUCCESS_REDIRECT` | ❌ | — | URL to redirect to after submission |

> **Tip:** Generate a secure API key with:
> ```bash
> python -c "import secrets; print(secrets.token_urlsafe(32))"
> ```

---

## 📝 HTML Form Example

Add this form to your static site:

```html
<form
  action="https://your-backend.example.com/submit?key=YOUR_API_KEY"
  method="POST"
>
  <!-- Honeypot field — hide this with CSS -->
  <input type="text" name="_gotcha" style="display: none;" tabindex="-1" autocomplete="off">

  <label for="name">Name</label>
  <input type="text" id="name" name="name" required>

  <label for="email">Email</label>
  <input type="email" id="email" name="email" required>

  <label for="message">Message</label>
  <textarea id="message" name="message" required></textarea>

  <button type="submit">Send</button>
</form>
```

### Using JavaScript (fetch)

```javascript
const form = document.getElementById('contact-form');
form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const formData = new FormData(form);

  const response = await fetch('https://your-backend.example.com/submit', {
    method: 'POST',
    headers: { 'X-API-Key': 'YOUR_API_KEY' },
    body: formData,
  });

  const result = await response.json();
  if (result.success) {
    alert('Message sent!');
  }
});
```

---

## 🔗 API Reference

### `POST /submit`

Receive a form submission and forward it via email.

**Authentication:** API key via `?key=` query param or `X-API-Key` header.

**Body:** `multipart/form-data` or `application/x-www-form-urlencoded`

**Response (JSON):**
```json
{
  "success": true,
  "message": "Form submitted successfully.",
  "redirect": null
}
```

**Response (Redirect):** If `SUCCESS_REDIRECT` is configured, returns `303 See Other`.

### `GET /health`

Health check endpoint.

```json
{ "status": "ok", "service": "static-form-backend" }
```

---

## 🚢 Deployment

### Railway

1. Fork this repo
2. Connect to [Railway](https://railway.app)
3. Add environment variables from `.env.example`
4. Deploy — Railway auto-detects the Dockerfile

### Render

1. Fork this repo
2. Create a new **Web Service** on [Render](https://render.com)
3. Connect your repo, select **Docker** runtime
4. Add environment variables
5. Deploy

### Fly.io

```bash
fly launch
fly secrets set API_KEY=your-key SMTP_HOST=smtp.gmail.com # ... etc
fly deploy
```

---

## 🔐 Security Best Practices

1. **Use a strong API key** — Generate with `secrets.token_urlsafe(32)`
2. **Restrict CORS origins** — Set `ALLOWED_ORIGINS` to your exact domain(s)
3. **Use app-specific passwords** — For Gmail, create an [App Password](https://myaccount.google.com/apppasswords)
4. **Enable rate limiting** — Keep the default or tighten it for production
5. **Use HTTPS** — Always deploy behind HTTPS (handled by your host)

---

## 📄 License

MIT — See [LICENSE](./LICENSE) for details.
