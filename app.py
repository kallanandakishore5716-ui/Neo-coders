import os
from dataclasses import dataclass
from typing import Dict, Any

from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    flash,
    jsonify,
    session,
    redirect,
    url_for,
    abort,
)
from models import db, User
import requests


load_dotenv()


GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

# Ensure the instance folder exists and use an absolute SQLite path to avoid
# issues with relative paths on Windows and special characters in the workspace path.
os.makedirs(app.instance_path, exist_ok=True)
db_path = os.path.join(app.instance_path, "app.db")
db_uri = os.getenv("DATABASE_URL") or f"sqlite:///{db_path.replace('\\', '/') }"
app.config.setdefault("SQLALCHEMY_DATABASE_URI", db_uri)
app.config.setdefault("SQLALCHEMY_TRACK_MODIFICATIONS", False)
db.init_app(app)


@dataclass
class GroqError(Exception):
    message: str


def call_groq(prompt: str, temperature: float = 0.4, max_tokens: int = 1500) -> str:
    """
    Call Groq's chat completion API with a single user prompt.
    """
    if not GROQ_API_KEY:
        raise GroqError(
            "GROQ_API_KEY is not set. Please create a .env file and define GROQ_API_KEY."
        )

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload: Dict[str, Any] = {
        "model": GROQ_MODEL,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are Sellion, an AI-powered revenue and sales co-pilot for B2B SaaS teams, "
                    "built on top of MarketAI Suite. You specialize in outbound campaigns, demo "
                    "generation, and pipeline acceleration across LinkedIn, email, and sales calls. "
                    "Return clear, well-structured, practical outputs that sales and marketing teams "
                    "can paste directly into their tools. Use concise headings, bullet points, and "
                    "short sections. Avoid unnecessary introductions or apologies."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }

    try:
        resp = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=60)
        if resp.status_code != 200:
            raise GroqError(
                f"Groq API error {resp.status_code}: {resp.text[:500]}"
            )
        data = resp.json()
        return data["choices"][0]["message"]["content"]
    except requests.RequestException as exc:
        raise GroqError(f"Network error while calling Groq API: {exc}") from exc
    except (KeyError, IndexError) as exc:
        raise GroqError(f"Unexpected Groq API response format: {exc}") from exc


def build_campaign_prompt(product: str, audience: str, platforms: str) -> str:
    return (
        "You are creating a go-to-market campaign for Sellion, an AI-powered sales engagement platform "
        "that helps B2B SaaS SDR and AE teams book more qualified demos with less manual work.\n\n"
        "Core context about Sellion:\n"
        "- Automates multi-channel outreach (LinkedIn, email, calls)\n"
        "- Uses AI to personalize messages at scale and prioritize best-fit prospects\n"
        "- Typical buyers: Heads of Sales, Revenue Leaders, SDR Managers at B2B SaaS companies (20–1000 employees)\n"
        "- Primary goals: more meetings booked, faster pipeline creation, higher win rates\n\n"
        "Generate a comprehensive marketing campaign strategy for Sellion based on the specific focus below.\n\n"
        "Required outputs:\n"
        "1. Campaign objectives (2–4 clear objectives)\n"
        "2. 5 targeted content ideas\n"
        "3. 3 variations of compelling ad copy\n"
        "4. Specific call-to-action suggestions tailored to each selected platform\n\n"
        "Please format the response with clear headings and bullet points.\n\n"
        f"Sellion campaign focus (feature / offer / motion):\n{product}\n\n"
        f"Target audience description:\n{audience}\n\n"
        f"Primary channels for this campaign:\n{platforms}\n"
    )


def build_pitch_prompt(product: str, persona: str, industry: str, company_size: str, budget_range: str) -> str:
    return (
        "Create a personalized, compelling B2B SaaS sales pitch for Sellion using the details below.\n\n"
        "Sellion context:\n"
        "- AI-powered sales engagement and revenue co-pilot\n"
        "- Helps SDRs and AEs orchestrate multi-channel outreach (LinkedIn, email, calls)\n"
        "- Surfaces best-fit prospects and suggests next-best-actions to move deals forward\n\n"
        "Required outputs:\n"
        "1. 30-second elevator pitch\n"
        "2. Clear value proposition\n"
        "3. 3–5 key differentiators versus typical alternatives\n"
        "4. Strategic call-to-action for the next step\n"
        "5. Short email template and LinkedIn message template\n\n"
        "Please format the response with headings and bullet lists where appropriate.\n\n"
        "Situation details:\n"
        f"- Sales motion / offer focus inside Sellion:\n{product}\n\n"
        f"- Customer persona and pain points:\n{persona}\n\n"
        f"Industry:\n{industry}\n\n"
        f"Company Size:\n{company_size}\n\n"
        f"Budget Range:\n{budget_range}\n"
    )


def build_lead_scoring_prompt(name: str, budget: str, need: str, urgency: str, notes: str) -> str:
    return (
        "You are an intelligent BANT-style lead qualification assistant working for Sellion, an "
        "AI-powered sales engagement platform for B2B SaaS revenue teams.\n\n"
        "Evaluate the lead across these dimensions: Budget, Need, Urgency, Authority.\n"
        "Return the following:\n"
        "1. Lead Qualification Score from 0–100\n"
        "   - 90–100: Hot lead (immediate follow-up)\n"
        "   - 75–89: Warm lead (priority follow-up)\n"
        "   - 60–74: Lukewarm lead (nurture)\n"
        "   - Below 60: Cold lead (defer or disqualify)\n"
        "2. Detailed scoring reasoning per dimension\n"
        "3. Estimated probability of conversion (%)\n"
        "4. Recommended next actions (3–5 bullets)\n\n"
        "Please format the response clearly with headings.\n\n"
        f"Lead Name:\n{name}\n\n"
        f"Budget:\n{budget}\n\n"
        f"Business Need:\n{need}\n\n"
        f"Urgency:\n{urgency}\n\n"
        f"Additional Notes:\n{notes}\n"
    )


@app.route("/")
def index():
    return render_template("index.html")


def login_required(func):
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to access that page.", "error")
            return redirect(url_for("login"))
        return func(*args, **kwargs)

    wrapper.__name__ = func.__name__
    return wrapper


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = (request.form.get("password") or "").strip()
        password_confirm = (request.form.get("password_confirm") or "").strip()

        if not username or not password:
            flash("Username and password are required.", "error")
        elif password != password_confirm:
            flash("Passwords do not match.", "error")
        else:
            with app.app_context():
                existing = User.query.filter_by(username=username).first()
                if existing:
                    flash("Username already taken.", "error")
                else:
                    # models.User expects an email; create a placeholder if none provided
                    email = f"{username}@example.com"
                    user = User(username=username, email=email)
                    user.set_password(password)
                    db.session.add(user)
                    db.session.commit()
                    session["user_id"] = user.id
                    flash("Account created. You are now logged in.", "success")
                    return redirect(url_for("index"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = (request.form.get("password") or "").strip()

        if not username or not password:
            flash("Please provide both username and password.", "error")
        else:
            with app.app_context():
                user = User.query.filter_by(username=username).first()
                if user and user.check_password(password):
                    session["user_id"] = user.id
                    flash("Logged in successfully.", "success")
                    return redirect(url_for("index"))
                else:
                    flash("Invalid username or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))


@app.route("/chatbot")
@login_required
def chatbot_page():
    return render_template("chatbot.html")


@app.route("/campaign", methods=["GET", "POST"])
def campaign():
    result = None
    if request.method == "POST":
        product = request.form.get("product", "").strip()
        audience = request.form.get("audience", "").strip()
        platforms = ", ".join(request.form.getlist("platforms")) or request.form.get(
            "platforms_text", ""
        )

        if not product or not audience:
            flash("Please provide at least product and target audience details.", "error")
        else:
            try:
                prompt = build_campaign_prompt(product, audience, platforms)
                result = call_groq(prompt)
            except GroqError as e:
                flash(str(e), "error")

    return render_template("campaign.html", result=result)


@app.route("/pitch", methods=["GET", "POST"])
def pitch():
    result = None
    if request.method == "POST":
        product = request.form.get("product", "").strip()
        persona = request.form.get("persona", "").strip()
        industry = request.form.get("industry", "").strip()
        company_size = request.form.get("company_size", "").strip()
        budget_range = request.form.get("budget_range", "").strip()

        if not product or not persona:
            flash("Please provide at least product and customer persona.", "error")
        else:
            try:
                prompt = build_pitch_prompt(
                    product, persona, industry, company_size, budget_range
                )
                result = call_groq(prompt)
            except GroqError as e:
                flash(str(e), "error")

    return render_template("pitch.html", result=result)


@app.route("/lead-scoring", methods=["GET", "POST"])
def lead_scoring():
    result = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        budget = request.form.get("budget", "").strip()
        need = request.form.get("need", "").strip()
        urgency = request.form.get("urgency", "").strip()
        notes = request.form.get("notes", "").strip()

        if not name or not budget or not need or not urgency:
            flash("Please fill in all required lead details.", "error")
        else:
            try:
                prompt = build_lead_scoring_prompt(name, budget, need, urgency, notes)
                result = call_groq(prompt)
            except GroqError as e:
                flash(str(e), "error")

    return render_template("lead_scoring.html", result=result)


# ---------- JSON API endpoints ----------


@app.route("/api/campaign", methods=["POST"])
def api_campaign():
    """
    JSON API for campaign generation.
    Expects JSON body: { "product": "...", "audience": "...", "platforms": "LinkedIn, Instagram" }
    """
    data = request.get_json(silent=True) or {}
    product = (data.get("product") or "").strip()
    audience = (data.get("audience") or "").strip()
    platforms = (data.get("platforms") or "").strip()

    if not product or not audience:
        return jsonify({"error": "Fields 'product' and 'audience' are required."}), 400

    try:
        prompt = build_campaign_prompt(product, audience, platforms)
        result = call_groq(prompt)
        return jsonify(
            {
                "product": product,
                "audience": audience,
                "platforms": platforms,
                "campaign": result,
            }
        )
    except GroqError as e:
        return jsonify({"error": str(e)}), 502


@app.route("/api/pitch", methods=["POST"])
def api_pitch():
    """
    JSON API for sales pitch generation.
    Expects JSON body with product & persona, optional: industry, company_size, budget_range.
    """
    data = request.get_json(silent=True) or {}
    product = (data.get("product") or "").strip()
    persona = (data.get("persona") or "").strip()
    industry = (data.get("industry") or "").strip()
    company_size = (data.get("company_size") or "").strip()
    budget_range = (data.get("budget_range") or "").strip()

    if not product or not persona:
        return jsonify({"error": "Fields 'product' and 'persona' are required."}), 400

    try:
        prompt = build_pitch_prompt(product, persona, industry, company_size, budget_range)
        result = call_groq(prompt)
        return jsonify(
            {
                "product": product,
                "persona": persona,
                "industry": industry,
                "company_size": company_size,
                "budget_range": budget_range,
                "pitch": result,
            }
        )
    except GroqError as e:
        return jsonify({"error": str(e)}), 502


@app.route("/api/lead-score", methods=["POST"])
def api_lead_score():
    """
    JSON API for lead scoring.
    Expects JSON body with: name, budget, need, urgency, optional notes.
    """
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    budget = (data.get("budget") or "").strip()
    need = (data.get("need") or "").strip()
    urgency = (data.get("urgency") or "").strip()
    notes = (data.get("notes") or "").strip()

    if not name or not budget or not need or not urgency:
        return (
            jsonify(
                {
                    "error": "Fields 'name', 'budget', 'need', and 'urgency' are required."
                }
            ),
            400,
        )

    try:
        prompt = build_lead_scoring_prompt(name, budget, need, urgency, notes)
        result = call_groq(prompt)
        return jsonify(
            {
                "name": name,
                "budget": budget,
                "need": need,
                "urgency": urgency,
                "notes": notes,
                "assessment": result,
            }
        )
    except GroqError as e:
        return jsonify({"error": str(e)}), 502


@app.route("/api/chat", methods=["POST"])
def api_chat():
    """Simple chatbot JSON API. Requires session authentication."""
    if not session.get("user_id"):
        return jsonify({"error": "Authentication required."}), 401

    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Field 'message' is required."}), 400

    try:
        # Pass a concise system/user context through call_groq
        result = call_groq(message, temperature=0.4, max_tokens=1000)
        return jsonify({"response": result})
    except GroqError as e:
        return jsonify({"error": str(e)}), 502


if __name__ == "__main__":
    # Development server configuration as described in the PDF
    app.run(host="127.0.0.1", port=5000, debug=True)

