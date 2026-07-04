# 🥦 NutriBot — AI-Powered Nutrition Agent

> **Personal AI Nutrition Coach built with Python Flask + IBM Watsonx.ai (Granite models)**
> Personalised meal plans · Calorie analysis · BMI calculator · Family diet support · Indian cuisine focus

---

## ✨ Features

| Feature | Description |
|---|---|
| 💬 **AI Chat** | Conversational nutrition coach powered by IBM Granite LLM |
| 📊 **Dashboard** | Macro split, daily tips, Indian superfood spotlight |
| 🍽️ **Meal Planner** | 7-day personalised Indian meal plan generation |
| ⚖️ **BMI Calculator** | BMI + BMR + TDEE with animated ring + AI advice |
| 🔍 **Calorie Analyser** | Nutritional breakdown of any Indian or global meal |
| 👨‍👩‍👧 **Family Plans** | Multi-member family meal planning with health accommodations |
| 👤 **Profile** | Save personal health data used to personalise all AI responses |
| 🌙 **Dark Mode** | Full dark/light theme toggle |
| 📱 **Mobile-first** | Responsive sidebar + Bootstrap 5 layout |

---

## 🗂️ Project Structure

```
nutrition-agent/
├── app.py                  ← Flask backend + Watsonx.ai + AGENT_INSTRUCTIONS
├── requirements.txt        ← Python dependencies
├── .env.example            ← Environment variable template
├── .env                    ← YOUR secrets (create from .env.example — never commit)
├── templates/
│   └── index.html          ← Full single-page HTML frontend
└── static/
    ├── css/
    │   └── style.css       ← Custom CSS (dark mode, chat UI, cards, animations)
    └── js/
        └── app.js          ← Frontend logic (chat, BMI, family, profile)
```

---

## ⚙️ Prerequisites

| Requirement | Notes |
|---|---|
| Python 3.10+ | `python --version` to check |
| pip | Usually bundled with Python |
| IBM Cloud account | [cloud.ibm.com](https://cloud.ibm.com) — free tier available |
| Watsonx.ai access | Enable Watsonx.ai service in your IBM Cloud account |

---

## 🚀 Local Setup — Step by Step

### 1. Clone / download the project

```bash
# If using git
git clone <your-repo-url>
cd nutrition-agent

# Or just navigate to the folder you downloaded
cd nutrition-agent
```

### 2. Create a Python virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure IBM Watsonx.ai credentials

#### a. Get your IBM API Key
1. Log in to [IBM Cloud](https://cloud.ibm.com)
2. Go to **Manage → Access (IAM) → API keys**
3. Click **Create an IBM Cloud API key**
4. Copy the key immediately (shown only once)

#### b. Get your Watsonx.ai Project ID
1. Open [IBM Watsonx.ai](https://dataplatform.cloud.ibm.com/wx/home)
2. Create a new project or open an existing one
3. Go to **Manage** tab → **General**
4. Copy the **Project ID**

#### c. Create your `.env` file

```bash
# Copy the template
cp .env.example .env
```

Then edit `.env` with your real values:

```env
IBM_API_KEY=your_actual_ibm_api_key
WATSONX_PROJECT_ID=your_actual_project_id
WATSONX_URL=https://us-south.ml.cloud.ibm.com
WATSONX_MODEL_ID=ibm/granite-3-8b-instruct
FLASK_SECRET_KEY=generate_a_random_string_here
FLASK_ENV=development
PORT=5000
```

> **Generate a secret key:**
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

### 5. Run the app

```bash
python app.py
```

Open your browser at **http://localhost:5000**

---

## 🎨 Customising AGENT_INSTRUCTIONS

The `AGENT_INSTRUCTIONS` dictionary at the top of `app.py` lets you fully customise the AI agent without touching any other code:

```python
AGENT_INSTRUCTIONS = {
    "name": "NutriBot",                    # Change the agent's name
    "tone": "friendly and motivating…",    # Adjust communication style
    "specialisations": [...],              # Add/remove diet expertise areas
    "indian_food_preferences": {...},      # Customise regional food lists
    "safety_rules": [...],                 # Add/remove guardrails
    "formatting": "...",                   # Change response format rules
    "proactive_tips": True,                # Toggle proactive tip generation
}
```

### Quick customisation examples

**Make it more formal:**
```python
"tone": "professional and clinical — like a registered dietitian in a consultation"
```

**Focus on South Indian cuisine:**
```python
"indian_food_preferences": {
    "regional_dishes": {
        "South": ["Idli", "Dosa", "Sambar", "Rasam", "Kootu", "Avial", "Puttu", "Appam"]
    }
}
```

**Add a custom safety rule:**
```python
"safety_rules": [
    ...existing rules...,
    "Always recommend consulting a paediatrician for children under 12."
]
```

**Switch to Keto specialisation:**
```python
"specialisations": [
    "Ketogenic diet",
    "Low-carb high-fat (LCHF)",
    "Carb cycling",
]
```

---

## 🤖 Available Watsonx.ai Granite Models

| Model ID | Description |
|---|---|
| `ibm/granite-3-8b-instruct` | ✅ Recommended — fast, instruction-tuned |
| `ibm/granite-13b-instruct-v2` | Larger, more detailed responses |
| `ibm/granite-20b-multilingual` | Best for multilingual (Hindi, etc.) |
| `ibm/granite-3-2b-instruct` | Fastest / lightest — good for quick replies |

Change the model by updating `WATSONX_MODEL_ID` in `.env`.

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serve the frontend |
| POST | `/api/chat` | AI chat with conversation history |
| POST | `/api/nutrition-plan` | Generate 7-day meal plan |
| POST | `/api/bmi` | BMI + TDEE calculation + AI advice |
| POST | `/api/family-plan` | Multi-member family meal plan |
| POST | `/api/calorie-analysis` | Nutritional breakdown of a meal |
| GET | `/api/health` | Health check / status |

---

## ☁️ Deployment Options

### Option A — IBM Code Engine (Recommended for IBM ecosystem)

1. Build and push your container:
   ```bash
   ibmcloud ce application create \
     --name nutribot \
     --image your-registry/nutribot:latest \
     --port 5000
   ```
2. Set environment variables in Code Engine console

### Option B — Railway / Render / Fly.io (Free tier available)

1. Push to GitHub
2. Connect your repo in the platform dashboard
3. Set all `.env` values as environment variables in the platform UI
4. Deploy — done!

### Option C — Docker

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

```bash
# Build and run
docker build -t nutribot .
docker run -p 5000:5000 --env-file .env nutribot
```

### Option D — Heroku

```bash
# Add a Procfile
echo "web: gunicorn app:app" > Procfile

heroku create your-nutribot-app
heroku config:set IBM_API_KEY=xxx WATSONX_PROJECT_ID=yyy ...
git push heroku main
```

---

## 🔒 Security Checklist

- [ ] `.env` is in `.gitignore` — never commit credentials
- [ ] `FLASK_SECRET_KEY` is a long random string
- [ ] Set `FLASK_ENV=production` in production deployments
- [ ] Rotate IBM API key regularly in IBM Cloud IAM
- [ ] Consider rate-limiting the `/api/chat` endpoint in production

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---|---|
| `IBM_API_KEY and WATSONX_PROJECT_ID must be set` | Ensure `.env` exists and values are filled in |
| `Agent unavailable` error in chat | Check IBM API key validity in IBM Cloud console |
| Bootstrap styles not loading | Check internet connection (CDN links used) |
| Chat history not persisting | Expected — history is session-only; profile is localStorage |
| Model not found error | Verify `WATSONX_MODEL_ID` matches an available model in your region |

---

## 📋 Requirements Summary

```
flask==3.0.3
flask-cors==4.0.1
python-dotenv==1.0.1
ibm-watsonx-ai==1.1.2
requests==2.32.3
gunicorn==22.0.0
```

---

## 📄 License

MIT License — free to use, modify, and deploy.

---

*Built with ❤️ using IBM Watsonx.ai Granite · Flask · Bootstrap 5*
