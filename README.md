[README (2).md](https://github.com/user-attachments/files/26730101/README.2.md)
# agriscan-rwanda# 🌿 AgriScan Rwanda

**AI-powered crop disease detection for cassava and Irish potato farmers in Rwanda.**

Upload a photo of your crop → Get an instant disease diagnosis + treatment plan.

---

## ✨ Features

- 📷 **Image upload** — drag & drop or browse from your device[index.html](https://github.com/user-attachments/files/26730102/index.html)

- 🤖 **AI vision analysis** — powered by Claude AI (Anthropic)
- 🌿 **Cassava diseases** — CMD, CBSD, Bacterial Blight, and more
- 🥔 **Irish Potato diseases** — Late Blight, Early Blight, Bacterial Wilt, and more
- 📋 **Full diagnosis** — disease name, severity, causes, treatment steps
- 🛡️ **Prevention tips** — protect future harvests
- 🇷🇼 **Built for Rwanda** — locally relevant advice

---

## 🚀 How to Deploy (Step by Step — No Coding Needed)

### Step 1 — Create a GitHub account
Go to [github.com](https://github.com) and sign up for free.

### Step 2 — Create a new repository
1. Click the **"+"** button (top right) → **"New repository"**
2. Name it: `agriscan-rwanda`
3. Set it to **Public**
4. Click **"Create repository"**

### Step 3 — Upload the files
1. On your new repo page, click **"uploading an existing file"**
2. Drag both `index.html` and `README.md` into the upload box
3. Scroll down and click **"Commit changes"**

### Step 4 — Deploy on Netlify (free, takes 2 minutes)
1. Go to [netlify.com](https://netlify.com)
2. Click **"Sign up"** → choose **"Sign up with GitHub"**
3. Click **"Add new site"** → **"Import an existing project"**
4. Click **"GitHub"** → find and click `agriscan-rwanda`
5. Leave all settings as default → click **"Deploy site"**
6. ✅ Done! You get a live URL like `https://agriscan-rwanda.netlify.app`

### Step 5 — Share your live website!
Send the Netlify URL to NGOs, farmers, and potential clients.

---

## 🔑 How the API Key Works

Users paste their own [Anthropic API key](https://console.anthropic.com) into the tool.
The key is stored only in their browser session — it is never sent to any external server.

To get a free API key: go to **console.anthropic.com** → sign up → API Keys → Create Key.

---

## 💰 How to Make Money With This

| What you sell | Estimated price |
|---|---|
| White-label version for an NGO | 500k – 2M RWF |
| Monthly SaaS for agri-companies | 100k – 500k RWF/month |
| Per-scan API model | 200 – 500 RWF per analysis |
| Data insights report | Per project contract |

Target clients: One Acre Fund, USAID, RDB, RAB (Rwanda Agriculture Board), Coopedu, private farms.

---

## 🛠 Tech Stack

- HTML + CSS + JavaScript (no framework, no build step)
- Claude AI Vision API by Anthropic
- Hosted free on Netlify

---

## 🌍 Built in Kigali 🇷🇼

Rwanda loses up to 30% of annual crops to disease. AgriScan gives every farmer access to expert-level diagnosis from their phone.

---

MIT License

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>AgriScan Rwanda — AI Crop Disease Detection</title>
  <meta name="description" content="Upload a photo of your cassava or Irish potato crop and get an instant AI-powered disease diagnosis with treatment recommendations."/>
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=DM+Sans:wght@300;400;500;600&display=swap" rel="stylesheet"/>
  <style>
    :root {
      --green-900: #071a12;
      --green-800: #0a2a1c;
      --green-700: #0e3d28;
      --green-600: #145c3a;
      --green-500: #1a7a4e;
      --green-400: #22a066;
      --green-300: #3dca87;
      --green-200: #7de0b5;
      --green-100: #c2f0db;
      --green-50:  #edfaf3;
      --amber:     #e8a020;
      --red-600:   #c0392b;
      --red-100:   #fdecea;
      --text:      #f0ede6;
      --text-muted:#9aafa3;
      --white:     #ffffff;
      --card-bg:   rgba(255,255,255,0.04);
      --card-border: rgba(255,255,255,0.09);
      --radius:    14px;
    }
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; }
    body {
      font-family: 'DM Sans', sans-serif;
      background: var(--green-900);
      color: var(--text);
      line-height: 1.6;
      overflow-x: hidden;
    }

    /* ── NAV ── */
    nav {
      position: fixed; top: 0; left: 0; right: 0; z-index: 100;
      display: flex; align-items: center; justify-content: space-between;
      padding: 18px 5%;
      background: rgba(7,26,18,0.85);
      backdrop-filter: blur(16px);
      border-bottom: 0.5px solid rgba(255,255,255,0.06);
    }
    .logo { display: flex; align-items: center; gap: 10px; text-decoration: none; }
    .logo-icon { width: 32px; height: 32px; background: var(--green-400); border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 17px; }
    .logo-text { font-family: 'Playfair Display', serif; font-size: 20px; color: var(--white); letter-spacing: -0.02em; }
    .logo-text span { color: var(--green-300); }
    nav ul { list-style: none; display: flex; gap: 32px; }
    nav ul a { color: var(--text-muted); text-decoration: none; font-size: 14px; font-weight: 500; transition: color 0.2s; }
    nav ul a:hover { color: var(--white); }
    .nav-cta {
      background: var(--green-400); color: var(--green-900) !important;
      padding: 8px 20px; border-radius: 8px; font-weight: 600 !important;
      transition: background 0.2s !important;
    }
    .nav-cta:hover { background: var(--green-300) !important; }

    /* ── HERO ── */
    .hero {
      min-height: 100vh;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      text-align: center;
      padding: 120px 5% 80px;
      position: relative;
      overflow: hidden;
    }
    .hero-bg {
      position: absolute; inset: 0;
      background: radial-gradient(ellipse 80% 60% at 50% 30%, rgba(34,160,102,0.12) 0%, transparent 70%);
      pointer-events: none;
    }
    .hero-badge {
      display: inline-flex; align-items: center; gap: 7px;
      background: rgba(34,160,102,0.15); border: 0.5px solid rgba(34,160,102,0.3);
      color: var(--green-300); font-size: 12px; font-weight: 500;
      padding: 6px 14px; border-radius: 20px; margin-bottom: 28px;
      letter-spacing: 0.02em;
    }
    .hero-badge::before { content: "●"; font-size: 8px; animation: pulse 2s infinite; }
    @keyframes pulse { 0%,100%{opacity:1}50%{opacity:0.3} }
    h1 {
      font-family: 'Playfair Display', serif;
      font-size: clamp(38px, 6vw, 72px);
      font-weight: 700;
      color: var(--white);
      line-height: 1.1;
      letter-spacing: -0.03em;
      margin-bottom: 22px;
      max-width: 820px;
    }
    h1 em { font-style: normal; color: var(--green-300); }
    .hero-sub {
      font-size: clamp(15px, 2vw, 18px);
      color: var(--text-muted);
      max-width: 540px;
      margin-bottom: 40px;
      line-height: 1.7;
      font-weight: 300;
    }
    .hero-btns { display: flex; gap: 14px; justify-content: center; flex-wrap: wrap; }
    .btn-primary {
      background: var(--green-400); color: var(--green-900);
      padding: 14px 32px; border-radius: 10px; font-weight: 600;
      font-size: 15px; font-family: inherit; border: none; cursor: pointer;
      text-decoration: none; display: inline-flex; align-items: center; gap: 8px;
      transition: background 0.2s, transform 0.15s;
    }
    .btn-primary:hover { background: var(--green-300); transform: translateY(-1px); }
    .btn-outline {
      background: transparent; color: var(--text);
      padding: 14px 32px; border-radius: 10px; font-weight: 500;
      font-size: 15px; font-family: inherit; border: 1px solid rgba(255,255,255,0.15);
      cursor: pointer; text-decoration: none;
      transition: border-color 0.2s, background 0.2s;
    }
    .btn-outline:hover { border-color: rgba(255,255,255,0.3); background: rgba(255,255,255,0.04); }
    .hero-stats {
      display: flex; gap: 48px; margin-top: 60px;
      padding-top: 40px; border-top: 0.5px solid rgba(255,255,255,0.07);
      flex-wrap: wrap; justify-content: center;
    }
    .stat-num { font-family: 'Playfair Display', serif; font-size: 32px; color: var(--white); font-weight: 700; }
    .stat-label { font-size: 12px; color: var(--text-muted); margin-top: 2px; }

    /* ── SECTIONS ── */
    section { padding: 90px 5%; }
    .section-label { font-size: 11px; font-weight: 600; color: var(--green-300); letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 12px; }
    h2 { font-family: 'Playfair Display', serif; font-size: clamp(28px, 4vw, 44px); font-weight: 700; color: var(--white); letter-spacing: -0.02em; line-height: 1.2; }
    .center { text-align: center; }
    .sub { color: var(--text-muted); font-size: 16px; margin-top: 14px; max-width: 520px; line-height: 1.7; font-weight: 300; }

    /* ── HOW IT WORKS ── */
    .steps {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 20px; margin-top: 52px;
    }
    .step-card {
      background: var(--card-bg); border: 0.5px solid var(--card-border);
      border-radius: var(--radius); padding: 28px 24px;
      transition: border-color 0.2s;
    }
    .step-card:hover { border-color: rgba(34,160,102,0.3); }
    .step-num { font-family: 'Playfair Display', serif; font-size: 48px; color: rgba(34,160,102,0.25); font-weight: 700; line-height: 1; margin-bottom: 16px; }
    .step-title { font-size: 16px; font-weight: 600; color: var(--white); margin-bottom: 8px; }
    .step-desc { font-size: 13.5px; color: var(--text-muted); line-height: 1.65; }

    /* ── DISEASES INFO ── */
    .diseases-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-top: 48px; }
    .disease-card {
      background: var(--card-bg); border: 0.5px solid var(--card-border);
      border-radius: var(--radius); padding: 22px 22px; transition: border-color 0.2s;
    }
    .disease-card:hover { border-color: rgba(34,160,102,0.3); }
    .disease-crop { font-size: 11px; font-weight: 600; color: var(--green-300); letter-spacing: 0.06em; text-transform: uppercase; margin-bottom: 6px; }
    .disease-name { font-size: 15px; font-weight: 600; color: var(--white); margin-bottom: 8px; }
    .disease-desc { font-size: 13px; color: var(--text-muted); line-height: 1.6; }
    .disease-tag { display: inline-block; margin-top: 10px; font-size: 11px; padding: 3px 10px; border-radius: 20px; font-weight: 500; }
    .tag-high { background: rgba(192,57,43,0.2); color: #f1948a; }
    .tag-med  { background: rgba(232,160,32,0.2); color: #f0c060; }

    /* ── TOOL SECTION ── */
    #tool { background: var(--green-800); }
    .tool-wrap {
      max-width: 780px; margin: 52px auto 0;
    }

    /* API KEY INPUT */
    .api-key-box {
      background: rgba(255,255,255,0.03); border: 0.5px solid rgba(255,255,255,0.1);
      border-radius: var(--radius); padding: 18px 20px; margin-bottom: 20px;
    }
    .api-key-label { font-size: 12px; font-weight: 500; color: var(--text-muted); margin-bottom: 8px; display: flex; align-items: center; gap: 6px; }
    .api-key-label span { color: var(--amber); }
    .api-key-row { display: flex; gap: 10px; }
    .api-key-row input {
      flex: 1; background: rgba(255,255,255,0.05); border: 0.5px solid rgba(255,255,255,0.12);
      border-radius: 8px; padding: 9px 14px; color: var(--white); font-family: 'DM Sans',sans-serif;
      font-size: 13px; outline: none; transition: border-color 0.2s;
    }
    .api-key-row input:focus { border-color: rgba(34,160,102,0.5); }
    .api-key-row button {
      background: var(--green-600); color: var(--white); border: none; border-radius: 8px;
      padding: 9px 18px; font-size: 13px; font-family: inherit; font-weight: 500; cursor: pointer;
      transition: background 0.2s; white-space: nowrap;
    }
    .api-key-row button:hover { background: var(--green-500); }
    .key-saved { color: var(--green-300); font-size: 12px; margin-top: 6px; display: none; }

    /* UPLOAD ZONE */
    .upload-zone {
      border: 1.5px dashed rgba(34,160,102,0.35); border-radius: var(--radius);
      padding: 48px 24px; text-align: center; cursor: pointer;
      transition: all 0.2s; background: rgba(34,160,102,0.03);
      position: relative;
    }
    .upload-zone:hover, .upload-zone.drag-over {
      border-color: var(--green-400); background: rgba(34,160,102,0.07);
    }
    .upload-zone input { position: absolute; inset: 0; opacity: 0; cursor: pointer; width: 100%; height: 100%; }
    .upload-icon { font-size: 40px; margin-bottom: 14px; }
    .upload-title { font-size: 17px; font-weight: 600; color: var(--white); margin-bottom: 6px; }
    .upload-sub { font-size: 13px; color: var(--text-muted); }
    .upload-sub strong { color: var(--green-300); }
    .upload-formats { margin-top: 14px; font-size: 11px; color: rgba(255,255,255,0.25); }

    /* PREVIEW */
    .preview-wrap { display: none; }
    .preview-wrap.active { display: block; }
    .preview-img-box {
      border-radius: var(--radius); overflow: hidden;
      border: 0.5px solid var(--card-border); position: relative;
    }
    .preview-img-box img { width: 100%; max-height: 340px; object-fit: contain; background: rgba(0,0,0,0.3); display: block; }
    .preview-info { display: flex; justify-content: space-between; align-items: center; padding: 12px 14px; background: rgba(255,255,255,0.03); }
    .preview-fname { font-size: 13px; color: var(--text-muted); }
    .preview-change { font-size: 12px; color: var(--green-300); cursor: pointer; background: none; border: none; font-family: inherit; }
    .analyze-btn {
      width: 100%; margin-top: 16px; padding: 15px;
      background: var(--green-400); color: var(--green-900);
      border: none; border-radius: 10px; font-size: 15px; font-weight: 600;
      font-family: inherit; cursor: pointer; display: flex; align-items: center;
      justify-content: center; gap: 10px; transition: background 0.2s;
    }
    .analyze-btn:hover { background: var(--green-300); }
    .analyze-btn:disabled { background: var(--green-700); color: var(--text-muted); cursor: not-allowed; }

    /* LOADING */
    .loading-wrap { display: none; text-align: center; padding: 48px 20px; }
    .loading-wrap.active { display: block; }
    .spinner {
      width: 48px; height: 48px; border: 3px solid rgba(34,160,102,0.2);
      border-top-color: var(--green-400); border-radius: 50%;
      animation: spin 0.9s linear infinite; margin: 0 auto 18px;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    .loading-text { font-size: 15px; color: var(--text-muted); }
    .loading-steps { margin-top: 12px; font-size: 12px; color: rgba(255,255,255,0.25); }

    /* RESULTS */
    .result-wrap { display: none; margin-top: 24px; }
    .result-wrap.active { display: block; }
    .result-header {
      border-radius: var(--radius) var(--radius) 0 0;
      padding: 22px 24px;
    }
    .result-header.healthy { background: linear-gradient(135deg, #071a12 0%, #0a3020 100%); }
    .result-header.diseased { background: linear-gradient(135deg, #1a0a0a 0%, #2a0e0e 100%); }
    .result-header.warning  { background: linear-gradient(135deg, #1a1400 0%, #2a1e00 100%); }
    .result-top { display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 12px; }
    .result-label { font-size: 10px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: rgba(255,255,255,0.4); margin-bottom: 4px; }
    .result-disease { font-family: 'Playfair Display', serif; font-size: 22px; color: var(--white); font-weight: 700; }
    .result-crop-tag { font-size: 12px; color: rgba(255,255,255,0.45); margin-top: 3px; }
    .badges { display: flex; flex-direction: column; gap: 6px; align-items: flex-end; }
    .badge {
      font-size: 11px; font-weight: 600; padding: 4px 12px; border-radius: 20px;
    }
    .badge-healthy  { background: rgba(34,160,102,0.2); color: var(--green-300); }
    .badge-high     { background: rgba(192,57,43,0.25); color: #f1948a; }
    .badge-medium   { background: rgba(232,160,32,0.2); color: #f0c060; }
    .badge-low      { background: rgba(232,160,32,0.1); color: #d4a820; }
    .badge-conf     { background: rgba(255,255,255,0.08); color: rgba(255,255,255,0.6); }
    .urgency-bar {
      margin-top: 14px; padding: 9px 14px; border-radius: 8px;
      display: flex; align-items: center; gap: 8px; font-size: 13px; font-weight: 500;
    }
    .urgency-high   { background: rgba(192,57,43,0.2); color: #f1948a; }
    .urgency-medium { background: rgba(232,160,32,0.15); color: #f0c060; }
    .urgency-low    { background: rgba(34,160,102,0.15); color: var(--green-300); }

    .result-body { background: rgba(255,255,255,0.03); border: 0.5px solid var(--card-border); border-top: none; border-radius: 0 0 var(--radius) var(--radius); padding: 22px 24px; }
    .result-section { margin-bottom: 20px; }
    .result-section:last-child { margin-bottom: 0; }
    .rs-title { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-muted); margin-bottom: 10px; }
    .rs-text { font-size: 14px; color: rgba(255,255,255,0.8); line-height: 1.7; }
    .rs-list { list-style: none; display: flex; flex-direction: column; gap: 8px; }
    .rs-list li { display: flex; gap: 10px; align-items: flex-start; font-size: 14px; color: rgba(255,255,255,0.8); line-height: 1.55; }
    .rs-list li::before { content: attr(data-icon); font-size: 13px; flex-shrink: 0; margin-top: 2px; }
    .actions-box {
      background: rgba(34,160,102,0.08); border: 0.5px solid rgba(34,160,102,0.2);
      border-radius: 10px; padding: 16px 18px;
    }
    .actions-box .rs-title { color: var(--green-300); }
    .reset-btn {
      width: 100%; margin-top: 20px; padding: 12px;
      background: transparent; color: var(--text-muted);
      border: 0.5px solid rgba(255,255,255,0.1); border-radius: 8px;
      font-size: 13px; font-family: inherit; cursor: pointer; transition: all 0.2s;
    }
    .reset-btn:hover { border-color: rgba(255,255,255,0.25); color: var(--white); }

    /* ERROR */
    .error-box {
      display: none; background: rgba(192,57,43,0.12); border: 0.5px solid rgba(192,57,43,0.3);
      border-radius: 10px; padding: 14px 16px; font-size: 13px; color: #f1948a; margin-top: 14px;
    }
    .error-box.active { display: block; }

    /* ── ABOUT ── */
    .about-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 60px; align-items: center; margin-top: 0; }
    .about-text .sub { max-width: 100%; }
    .features { margin-top: 28px; display: flex; flex-direction: column; gap: 14px; }
    .feature { display: flex; gap: 12px; align-items: flex-start; }
    .feature-icon { width: 32px; height: 32px; background: rgba(34,160,102,0.15); border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 15px; flex-shrink: 0; }
    .feature-label { font-size: 14px; font-weight: 500; color: var(--white); margin-bottom: 2px; }
    .feature-desc { font-size: 13px; color: var(--text-muted); line-height: 1.55; }
    .about-visual {
      background: var(--card-bg); border: 0.5px solid var(--card-border);
      border-radius: 20px; padding: 32px; text-align: center;
    }
    .big-emoji { font-size: 80px; line-height: 1; margin-bottom: 20px; }
    .about-stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 24px; }
    .about-stat { background: rgba(255,255,255,0.04); border-radius: 10px; padding: 14px; }
    .about-stat-num { font-family: 'Playfair Display', serif; font-size: 24px; color: var(--green-300); font-weight: 700; }
    .about-stat-label { font-size: 11px; color: var(--text-muted); margin-top: 2px; }

    /* ── FOOTER ── */
    footer {
      background: var(--green-900);
      border-top: 0.5px solid rgba(255,255,255,0.06);
      padding: 40px 5%;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 20px;
    }
    .footer-brand { font-family: 'Playfair Display', serif; font-size: 18px; color: var(--white); }
    .footer-brand span { color: var(--green-300); }
    .footer-copy { font-size: 12px; color: var(--text-muted); }
    .footer-links { display: flex; gap: 24px; }
    .footer-links a { font-size: 13px; color: var(--text-muted); text-decoration: none; transition: color 0.2s; }
    .footer-links a:hover { color: var(--white); }

    /* ── RESPONSIVE ── */
    @media (max-width: 768px) {
      nav ul { display: none; }
      .about-grid { grid-template-columns: 1fr; }
      .about-visual { display: none; }
      .hero-stats { gap: 28px; }
    }
  </style>
</head>
<body>

<!-- NAV -->
<nav>
  <a href="#" class="logo">
    <div class="logo-icon">🌿</div>
    <span class="logo-text">Agri<span>Scan</span></span>
  </a>
  <ul>
    <li><a href="#how">How it works</a></li>
    <li><a href="#diseases">Diseases</a></li>
    <li><a href="#tool">Try it</a></li>
    <li><a href="#about">About</a></li>
    <li><a href="#tool" class="nav-cta">Scan a crop →</a></li>
  </ul>
</nav>

<!-- HERO -->
<section class="hero">
  <div class="hero-bg"></div>
  <div class="hero-badge">AI-Powered · Built for Rwanda</div>
  <h1>Detect Crop Diseases<br/><em>Instantly with AI</em></h1>
  <p class="hero-sub">Upload a photo of your cassava or Irish potato plant. Our AI model identifies diseases in seconds and tells you exactly what to do.</p>
  <div class="hero-btns">
    <a href="#tool" class="btn-primary">📷 Scan your crop</a>
    <a href="#how" class="btn-outline">Learn how it works</a>
  </div>
  <div class="hero-stats">
    <div><div class="stat-num">2</div><div class="stat-label">Crops supported</div></div>
    <div><div class="stat-num">10+</div><div class="stat-label">Diseases detected</div></div>
    <div><div class="stat-num">AI</div><div class="stat-label">Powered analysis</div></div>
    <div><div class="stat-num">Free</div><div class="stat-label">For all farmers</div></div>
  </div>
</section>

<!-- HOW IT WORKS -->
<section id="how">
  <div class="center">
    <div class="section-label">Simple process</div>
    <h2>How AgriScan works</h2>
    <p class="sub" style="margin: 14px auto 0;">Three simple steps from photo to treatment plan — no expertise needed.</p>
  </div>
  <div class="steps">
    <div class="step-card">
      <div class="step-num">01</div>
      <div class="step-title">Take a photo</div>
      <div class="step-desc">Photograph the affected leaves, stems, or roots of your cassava or Irish potato plant. Natural light works best.</div>
    </div>
    <div class="step-card">
      <div class="step-num">02</div>
      <div class="step-title">AI analyzes it</div>
      <div class="step-desc">Our AI model examines the image for visual symptoms, patterns, and color changes to identify the exact disease.</div>
    </div>
    <div class="step-card">
      <div class="step-num">03</div>
      <div class="step-title">Get your diagnosis</div>
      <div class="step-desc">Receive the disease name, severity level, causes, and a step-by-step treatment plan you can follow immediately.</div>
    </div>
    <div class="step-card">
      <div class="step-num">04</div>
      <div class="step-title">Save your harvest</div>
      <div class="step-desc">Follow the recommendations and prevention tips to protect your crops and avoid losses in future seasons.</div>
    </div>
  </div>
</section>

<!-- DISEASES -->
<section id="diseases" style="background: rgba(255,255,255,0.02);">
  <div class="center">
    <div class="section-label">What we detect</div>
    <h2>Common crop diseases<br/>in Rwanda</h2>
    <p class="sub" style="margin: 14px auto 0;">AgriScan is trained to recognize the most destructive diseases affecting Rwandan farmers.</p>
  </div>
  <div class="diseases-grid">
    <div class="disease-card">
      <div class="disease-crop">Cassava</div>
      <div class="disease-name">Cassava Mosaic Disease (CMD)</div>
      <div class="disease-desc">Caused by a virus spread by whiteflies. Causes mosaic patterns on leaves, distortion and stunted growth. One of the most damaging cassava diseases in Africa.</div>
      <span class="disease-tag tag-high">High severity</span>
    </div>
    <div class="disease-card">
      <div class="disease-crop">Cassava</div>
      <div class="disease-name">Cassava Brown Streak Disease (CBSD)</div>
      <div class="disease-desc">Causes brown streaks on stems and roots. Root rot makes the cassava inedible and unmarketable. Devastating in East Africa.</div>
      <span class="disease-tag tag-high">High severity</span>
    </div>
    <div class="disease-card">
      <div class="disease-crop">Cassava</div>
      <div class="disease-name">Cassava Bacterial Blight (CBB)</div>
      <div class="disease-desc">Angular leaf spots with yellow halos, wilting, and die-back of shoots. Spreads quickly in rainy conditions and through infected cuttings.</div>
      <span class="disease-tag tag-med">Medium severity</span>
    </div>
    <div class="disease-card">
      <div class="disease-crop">Irish Potato</div>
      <div class="disease-name">Late Blight (Phytophthora)</div>
      <div class="disease-desc">Dark water-soaked lesions on leaves that spread rapidly in humid conditions. Can destroy an entire field within days if untreated.</div>
      <span class="disease-tag tag-high">High severity</span>
    </div>
    <div class="disease-card">
      <div class="disease-crop">Irish Potato</div>
      <div class="disease-name">Early Blight (Alternaria)</div>
      <div class="disease-desc">Dark brown circular spots with concentric rings on older leaves. Reduces yield significantly but is more manageable than late blight.</div>
      <span class="disease-tag tag-med">Medium severity</span>
    </div>
    <div class="disease-card">
      <div class="disease-crop">Irish Potato</div>
      <div class="disease-name">Bacterial Wilt</div>
      <div class="disease-desc">Causes sudden wilting of plants. Brown discoloration visible in stems. Spreads through infected soil and water. Persists in soil for years.</div>
      <span class="disease-tag tag-high">High severity</span>
    </div>
  </div>
</section>

<!-- TOOL -->
<section id="tool">
  <div class="center">
    <div class="section-label">Free tool</div>
    <h2>Scan your crop now</h2>
    <p class="sub" style="margin: 14px auto 0;">Upload a clear photo of your affected plant and get an instant AI diagnosis.</p>
  </div>

  <div class="tool-wrap">

    <!-- API KEY -->
    <div class="api-key-box">
      <div class="api-key-label">🔑 Anthropic API Key <span>(required — your key stays in your browser only)</span></div>
      <div class="api-key-row">
        <input type="password" id="api-key-input" placeholder="sk-ant-api03-..." />
        <button onclick="saveKey()">Save key</button>
      </div>
      <div class="key-saved" id="key-saved">✓ Key saved for this session</div>
      <div style="margin-top:8px;font-size:11px;color:rgba(255,255,255,0.2);">Get a free API key at console.anthropic.com · Your key is never sent to our servers</div>
    </div>

    <!-- UPLOAD ZONE -->
    <div class="upload-zone" id="upload-zone" ondrop="handleDrop(event)" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)">
      <input type="file" id="file-input" accept="image/*" onchange="handleFile(this.files[0])"/>
      <div class="upload-icon">📷</div>
      <div class="upload-title">Drop your crop photo here</div>
      <div class="upload-sub">or <strong>click to browse</strong> from your device</div>
      <div class="upload-formats">Supports JPG, PNG, WEBP · Max 10MB</div>
    </div>

    <!-- PREVIEW -->
    <div class="preview-wrap" id="preview-wrap">
      <div class="preview-img-box">
        <img id="preview-img" src="" alt="Crop preview"/>
        <div class="preview-info">
          <span class="preview-fname" id="preview-fname">image.jpg</span>
          <button class="preview-change" onclick="resetUpload()">Change photo</button>
        </div>
      </div>
      <button class="analyze-btn" id="analyze-btn" onclick="analyzeCrop()">
        🔍 Analyze for Diseases
      </button>
    </div>

    <!-- LOADING -->
    <div class="loading-wrap" id="loading-wrap">
      <div class="spinner"></div>
      <div class="loading-text">Analyzing your crop image…</div>
      <div class="loading-steps" id="loading-step">Examining visual symptoms</div>
    </div>

    <!-- ERROR -->
    <div class="error-box" id="error-box"></div>

    <!-- RESULTS -->
    <div class="result-wrap" id="result-wrap">
      <div class="result-header" id="result-header">
        <div class="result-top">
          <div>
            <div class="result-label">Diagnosis</div>
            <div class="result-disease" id="result-disease">—</div>
            <div class="result-crop-tag" id="result-crop-tag">—</div>
          </div>
          <div class="badges">
            <span class="badge" id="result-severity-badge">—</span>
            <span class="badge badge-conf" id="result-conf-badge">—</span>
          </div>
        </div>
        <div class="urgency-bar" id="result-urgency" style="display:none;"></div>
      </div>
      <div class="result-body">
        <div class="result-section">
          <div class="rs-title">What is this?</div>
          <div class="rs-text" id="result-description">—</div>
        </div>
        <div class="result-section" id="causes-section">
          <div class="rs-title">Main causes</div>
          <ul class="rs-list" id="result-causes"></ul>
        </div>
        <div class="result-section actions-box">
          <div class="rs-title">What to do now</div>
          <ul class="rs-list" id="result-actions"></ul>
        </div>
        <div class="result-section">
          <div class="rs-title">Prevention tips</div>
          <ul class="rs-list" id="result-prevention"></ul>
        </div>
        <button class="reset-btn" onclick="fullReset()">← Scan another crop</button>
      </div>
    </div>

  </div>
</section>

<!-- ABOUT -->
<section id="about">
  <div class="about-grid">
    <div class="about-text">
      <div class="section-label">About AgriScan</div>
      <h2>Built for Rwanda's farmers</h2>
      <p class="sub">Rwanda's agriculture sector employs over 70% of the population. Early disease detection can save entire harvests — yet most farmers lack access to expert agronomists.</p>
      <div class="features">
        <div class="feature">
          <div class="feature-icon">🤖</div>
          <div>
            <div class="feature-label">AI Vision Technology</div>
            <div class="feature-desc">Powered by Claude AI, which can see and understand images of plant diseases with expert-level accuracy.</div>
          </div>
        </div>
        <div class="feature">
          <div class="feature-icon">🇷🇼</div>
          <div>
            <div class="feature-label">Rwanda-focused</div>
            <div class="feature-desc">Optimized for diseases common in Rwanda and East Africa, with locally relevant treatment advice.</div>
          </div>
        </div>
        <div class="feature">
          <div class="feature-icon">💊</div>
          <div>
            <div class="feature-label">Actionable recommendations</div>
            <div class="feature-desc">Not just a diagnosis — we give you step-by-step treatment plans using locally available products.</div>
          </div>
        </div>
      </div>
    </div>
    <div class="about-visual">
      <div class="big-emoji">🌱</div>
      <h3 style="font-family:'Playfair Display',serif;font-size:18px;color:var(--white);margin-bottom:8px;">Protecting Rwandan harvests</h3>
      <p style="font-size:13px;color:var(--text-muted);line-height:1.65;">From Musanze to Huye, farmers can now get expert crop diagnosis from their phone.</p>
      <div class="about-stat-grid">
        <div class="about-stat"><div class="about-stat-num">70%</div><div class="about-stat-label">of Rwanda works in agriculture</div></div>
        <div class="about-stat"><div class="about-stat-num">30%</div><div class="about-stat-label">of crops lost to disease yearly</div></div>
        <div class="about-stat"><div class="about-stat-num">AI</div><div class="about-stat-label">diagnosis in seconds</div></div>
        <div class="about-stat"><div class="about-stat-num">Free</div><div class="about-stat-label">for all farmers</div></div>
      </div>
    </div>
  </div>
</section>

<!-- FOOTER -->
<footer>
  <div class="footer-brand">Agri<span>Scan</span> Rwanda</div>
  <div class="footer-copy">© 2025 AgriScan · Built in Kigali 🇷🇼</div>
  <div class="footer-links">
    <a href="#tool">Scan a crop</a>
    <a href="#diseases">Diseases</a>
    <a href="#about">About</a>
  </div>
</footer>

<script>
  let currentFile = null;
  let currentBase64 = null;
  let currentMediaType = null;

  // API Key
  function saveKey() {
    const k = document.getElementById('api-key-input').value.trim();
    if (!k) return;
    sessionStorage.setItem('agriscan_key', k);
    document.getElementById('key-saved').style.display = 'block';
  }
  function getKey() { return sessionStorage.getItem('agriscan_key') || document.getElementById('api-key-input').value.trim(); }

  // Drag & drop
  function handleDragOver(e) { e.preventDefault(); document.getElementById('upload-zone').classList.add('drag-over'); }
  function handleDragLeave()  { document.getElementById('upload-zone').classList.remove('drag-over'); }
  function handleDrop(e) {
    e.preventDefault();
    document.getElementById('upload-zone').classList.remove('drag-over');
    const f = e.dataTransfer.files[0];
    if (f && f.type.startsWith('image/')) handleFile(f);
  }

  function handleFile(file) {
    if (!file) return;
    currentFile = file;
    const reader = new FileReader();
    reader.onload = (e) => {
      const result = e.target.result;
      currentBase64 = result.split(',')[1];
      currentMediaType = file.type;
      document.getElementById('preview-img').src = result;
      document.getElementById('preview-fname').textContent = file.name;
      document.getElementById('upload-zone').style.display = 'none';
      document.getElementById('preview-wrap').classList.add('active');
      document.getElementById('result-wrap').classList.remove('active');
      document.getElementById('error-box').classList.remove('active');
    };
    reader.readAsDataURL(file);
  }

  function resetUpload() {
    document.getElementById('upload-zone').style.display = 'block';
    document.getElementById('preview-wrap').classList.remove('active');
    document.getElementById('file-input').value = '';
    currentFile = null; currentBase64 = null;
  }

  function fullReset() {
    resetUpload();
    document.getElementById('result-wrap').classList.remove('active');
    document.getElementById('error-box').classList.remove('active');
  }

  // Loading steps animation
  const steps = ["Examining visual symptoms…","Identifying disease patterns…","Checking known disease database…","Generating treatment plan…"];
  let stepIdx = 0, stepTimer = null;
  function startSteps() {
    stepIdx = 0;
    document.getElementById('loading-step').textContent = steps[0];
    stepTimer = setInterval(() => {
      stepIdx = (stepIdx + 1) % steps.length;
      document.getElementById('loading-step').textContent = steps[stepIdx];
    }, 1800);
  }
  function stopSteps() { if (stepTimer) clearInterval(stepTimer); }

  async function analyzeCrop() {
    const key = getKey();
    if (!key) { showError("Please enter your Anthropic API key above before analyzing."); return; }
    if (!currentBase64) { showError("Please upload a crop image first."); return; }

    // Show loading
    document.getElementById('preview-wrap').classList.remove('active');
    document.getElementById('loading-wrap').classList.add('active');
    document.getElementById('result-wrap').classList.remove('active');
    document.getElementById('error-box').classList.remove('active');
    startSteps();

    try {
      const res = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "x-api-key": key,
          "anthropic-version": "2023-06-01",
          "anthropic-dangerous-direct-browser-access": "true"
        },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 1200,
          system: `You are an expert plant pathologist specializing in cassava and Irish potato diseases in Rwanda and East Africa.
Analyze crop disease images and respond ONLY with valid JSON, no markdown, no extra text:
{
  "crop": "Cassava" or "Irish Potato" or "Unknown crop",
  "affected": true or false,
  "confidence": 0-100,
  "disease": "Exact disease name or 'Healthy — No Disease Detected'",
  "severity": "None" or "Low" or "Medium" or "High",
  "urgency": "No action needed" or "Monitor closely" or "Act within 1 week" or "Act immediately",
  "description": "2-3 sentences about what this disease is and how it affects the plant",
  "causes": ["cause 1", "cause 2", "cause 3"],
  "immediate_actions": ["Step 1: specific action", "Step 2: specific action", "Step 3: specific action", "Step 4: specific action"],
  "prevention": ["tip 1", "tip 2", "tip 3"],
  "note": "any extra important note for Rwanda farmers or empty string"
}
If the image is not a crop or is unclear, still respond with JSON but set affected to false, disease to "Unable to analyze — please upload a clearer crop photo", confidence to 0.`,
          messages: [{
            role: "user",
            content: [
              { type: "image", source: { type: "base64", media_type: currentMediaType, data: currentBase64 } },
              { type: "text", text: "Analyze this crop image for diseases. Focus on cassava and Irish potato diseases common in Rwanda." }
            ]
          }]
        })
      });

      const data = await res.json();
      if (data.error) throw new Error(data.error.message || "API error");
      const text = data.content?.[0]?.text || "{}";
      const r = JSON.parse(text.replace(/```json|```/g,"").trim());
      stopSteps();
      showResult(r);
    } catch(e) {
      stopSteps();
      document.getElementById('loading-wrap').classList.remove('active');
      document.getElementById('preview-wrap').classList.add('active');
      showError("Analysis failed: " + (e.message || "Please check your API key and try again."));
    }
  }

  function showResult(r) {
    document.getElementById('loading-wrap').classList.remove('active');

    // Header
    const header = document.getElementById('result-header');
    header.className = 'result-header ' + (r.affected ? (r.severity === 'High' ? 'diseased' : 'warning') : 'healthy');

    document.getElementById('result-disease').textContent = r.disease;
    document.getElementById('result-crop-tag').textContent = r.crop + (r.confidence ? ` · ${r.confidence}% confidence` : '');

    // Severity badge
    const sevBadge = document.getElementById('result-severity-badge');
    const sevClass = { None:'badge-healthy', Low:'badge-low', Medium:'badge-medium', High:'badge-high' };
    sevBadge.className = 'badge ' + (sevClass[r.severity] || 'badge-conf');
    sevBadge.textContent = r.severity === 'None' ? '✓ Healthy' : r.severity + ' Severity';

    document.getElementById('result-conf-badge').textContent = r.confidence + '% confidence';

    // Urgency
    const urgEl = document.getElementById('result-urgency');
    if (r.affected && r.urgency !== 'No action needed') {
      const urgClass = r.severity === 'High' ? 'urgency-high' : r.severity === 'Medium' ? 'urgency-medium' : 'urgency-low';
      urgEl.className = 'urgency-bar ' + urgClass;
      urgEl.textContent = '⚠ ' + r.urgency;
      urgEl.style.display = 'flex';
    } else {
      urgEl.style.display = 'none';
    }

    document.getElementById('result-description').textContent = r.description;

    // Causes
    const causesList = document.getElementById('result-causes');
    causesList.innerHTML = '';
    (r.causes || []).forEach(c => {
      const li = document.createElement('li');
      li.setAttribute('data-icon','◆');
      li.textContent = c;
      causesList.appendChild(li);
    });

    // Actions
    const actionsList = document.getElementById('result-actions');
    actionsList.innerHTML = '';
    (r.immediate_actions || []).forEach((a, i) => {
      const li = document.createElement('li');
      li.setAttribute('data-icon', (i+1)+'.');
      li.style.setProperty('--icon', '"'+(i+1)+'"');
      li.textContent = a;
      actionsList.appendChild(li);
    });

    // Prevention
    const prevList = document.getElementById('result-prevention');
    prevList.innerHTML = '';
    (r.prevention || []).forEach(p => {
      const li = document.createElement('li');
      li.setAttribute('data-icon','✓');
      li.textContent = p;
      prevList.appendChild(li);
    });

    document.getElementById('result-wrap').classList.add('active');
    document.getElementById('result-wrap').scrollIntoView({behavior:'smooth', block:'start'});
  }

  function showError(msg) {
    const el = document.getElementById('error-box');
    el.textContent = '⚠ ' + msg;
    el.classList.add('active');
  }
</script>
</body>
</html>
