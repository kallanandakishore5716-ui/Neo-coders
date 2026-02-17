## MarketAI Suite – AI-Powered Sales & Marketing Platform

This is a Flask web app based on your MarketAI Suite PDF. It uses Groq's LLaMA 3.3 70B model to:

- **Generate marketing campaigns** (objectives, content ideas, ad copy, CTAs)
- **Create intelligent sales pitches** (elevator pitch, value prop, differentiators, outreach templates)
- **Score and qualify leads** (0–100 score, reasoning, conversion probability, next actions)

### 1. Create and activate a virtual environment (recommended)

From your workspace folder (`c:\Users\KISHORE\#Neo Coders`), run:

```bash
python -m venv .venv
```

Then activate:

- **PowerShell (Windows)**:

  ```bash
  .venv\Scripts\Activate.ps1
  ```

- **Command Prompt (Windows)**:

  ```bash
  .venv\Scripts\activate.bat
  ```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Groq API key

1. Copy `.env.example` to `.env`
2. In `.env`, set:

```bash
GROQ_API_KEY=your_real_groq_api_key_here
SECRET_KEY=any_random_string_for_dev
```

Get your API key from the Groq console (`https://console.groq.com`).

### 4. Run the app

From the project folder:

```bash
python app.py
```

Then open your browser and go to:

```text
http://127.0.0.1:5000
```

You can access:

- **Dashboard** – `/`
- **Campaign Generator** – `/campaign`
- **Sales Pitch Generator** – `/pitch`
- **Lead Scoring** – `/lead-scoring`

