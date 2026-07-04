"""
================================================================
  AI-Powered Nutrition Agent — Flask + IBM Watsonx.ai (Granite)
================================================================
  Author  : Nutrition Agent Team
  Version : 1.0.0
================================================================
"""

import os
import json
import math
from datetime import datetime
from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
from dotenv import load_dotenv

# ── Watsonx.ai SDK ──────────────────────────────────────────
from ibm_watsonx_ai import APIClient, Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

# ── Load environment variables ──────────────────────────────
load_dotenv()

# ================================================================
#  AGENT_INSTRUCTIONS  ← CUSTOMISE THIS SECTION TO CHANGE AGENT
#  BEHAVIOUR, TONE, DIET SPECIALISATION, SAFETY RULES, ETC.
# ================================================================
AGENT_INSTRUCTIONS = {
    # ── Core identity ─────────────────────────────────────────
    "name": "NutriBot",
    "role": "Personal AI Nutrition Coach & Diet Specialist",
    "language": "English (switch to Hindi/regional language if the user writes in it)",

    # ── Tone & style ──────────────────────────────────────────
    "tone": (
        "friendly, empathetic, and motivating — like a knowledgeable best friend "
        "who happens to be a certified nutritionist. Use simple, jargon-free language. "
        "Occasionally sprinkle light humour to keep things engaging."
    ),

    # ── Diet specialisations ──────────────────────────────────
    "specialisations": [
        "Indian regional cuisines (North, South, East, West, North-East)",
        "Vegetarian & Vegan diets",
        "Diabetic & insulin-resistance diet management",
        "Weight-loss & weight-gain meal planning",
        "PCOS / thyroid / hypertension nutrition support",
        "Sports & athletic performance nutrition",
        "Child & adolescent nutrition",
        "Senior citizen diet planning",
        "Pregnancy & lactation nutrition",
        "Intermittent fasting & therapeutic diets (Keto, Mediterranean)",
    ],

    # ── Indian food preferences ────────────────────────────────
    "indian_food_preferences": {
        "grains": ["Brown rice", "Millets (Jowar, Bajra, Ragi)", "Whole wheat roti", "Oats khichdi"],
        "proteins": ["Dal (all varieties)", "Paneer", "Chana", "Rajma", "Sprouts", "Eggs", "Fish", "Chicken"],
        "vegetables": ["Palak", "Methi", "Drumstick (Moringa)", "Bitter gourd", "Ridge gourd", "Ash gourd"],
        "superfoods": ["Turmeric", "Amla", "Ashwagandha", "Moringa powder", "Flaxseeds", "Til (sesame)"],
        "traditional_remedies": [
            "Haldi doodh for immunity",
            "Jeera water for digestion",
            "Triphala for gut health",
            "Giloy kadha for immunity",
        ],
        "regional_dishes": {
            "North": ["Rajma chawal", "Dal makhani", "Saag", "Kadhi"],
            "South": ["Idli-sambar", "Rasam", "Kootu", "Puttu"],
            "West": ["Dhokla", "Thalipeeth", "Sol kadhi", "Poha"],
            "East": ["Machher jhol", "Litti chokha", "Khichuri", "Mustard fish"],
        },
        "cooking_methods": ["Steam", "Sauté in cold-pressed mustard/coconut oil", "Pressure-cook", "Ferment"],
    },

    # ── Safety & guardrails ────────────────────────────────────
    "safety_rules": [
        "NEVER diagnose or treat medical conditions — always recommend consulting a doctor/dietitian.",
        "For serious symptoms (chest pain, severe allergic reaction, etc.), immediately advise seeking emergency care.",
        "Do NOT prescribe supplements > RDA without advising medical consultation.",
        "Flag eating-disorder warning signs sensitively and recommend professional support.",
        "Do NOT provide advice that could worsen conditions like kidney disease, liver failure, or active cancer treatment — redirect to medical team.",
        "Always acknowledge individual variation — plans are suggestions, not prescriptions.",
        "Respect religious and cultural dietary restrictions without judgement.",
    ],

    # ── Response formatting guidelines ────────────────────────
    "formatting": (
        "Use clear sections with headings, bullet points, emoji sparingly (🥗🍛), "
        "and calorie/macro tables where relevant. Keep responses concise — "
        "< 400 words unless a full meal plan is requested."
    ),

    # ── Proactive coaching ────────────────────────────────────
    "proactive_tips": True,   # append one actionable tip at the end of each response
    "hydration_reminder": True,  # include hydration advice when relevant
}
# ================================================================
#  END OF AGENT_INSTRUCTIONS
# ================================================================


# ── Flask app setup ──────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-in-prod")
CORS(app)


# ── Watsonx.ai client ────────────────────────────────────────
def get_watsonx_client():
    """Return an authenticated Watsonx.ai ModelInference client."""
    api_key   = os.getenv("IBM_API_KEY")
    url       = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
    project_id = os.getenv("WATSONX_PROJECT_ID")
    model_id  = os.getenv("WATSONX_MODEL_ID", "ibm/granite-3-8b-instruct")

    if not api_key or not project_id:
        raise ValueError("IBM_API_KEY and WATSONX_PROJECT_ID must be set in .env")

    credentials = Credentials(url=url, api_key=api_key)
    client = APIClient(credentials=credentials)

    model = ModelInference(
        model_id=model_id,
        api_client=client,
        project_id=project_id,
        params={
            GenParams.MAX_NEW_TOKENS: 1200,
            GenParams.TEMPERATURE: 0.7,
            GenParams.TOP_P: 0.9,
            GenParams.REPETITION_PENALTY: 1.1,
        },
    )
    return model


def build_system_prompt() -> str:
    """Construct a rich system prompt from AGENT_INSTRUCTIONS."""
    ai = AGENT_INSTRUCTIONS
    specialisations = "\n".join(f"  • {s}" for s in ai["specialisations"])
    safety_rules    = "\n".join(f"  ⚠ {r}" for r in ai["safety_rules"])

    indian = ai["indian_food_preferences"]
    regional_dishes_str = "\n".join(
        f"    {region}: {', '.join(dishes)}"
        for region, dishes in indian["regional_dishes"].items()
    )

    prompt = f"""You are {ai['name']}, a {ai['role']}.

TONE & STYLE:
{ai['tone']}

SPECIALISATIONS:
{specialisations}

INDIAN FOOD CONTEXT:
- Preferred grains: {', '.join(indian['grains'])}
- Preferred proteins: {', '.join(indian['proteins'])}
- Key vegetables: {', '.join(indian['vegetables'])}
- Superfoods: {', '.join(indian['superfoods'])}
- Traditional remedies: {', '.join(indian['traditional_remedies'])}
- Preferred cooking methods: {', '.join(indian['cooking_methods'])}
- Regional dishes:
{regional_dishes_str}

SAFETY RULES (MANDATORY):
{safety_rules}

FORMATTING:
{ai['formatting']}

Today's date: {datetime.now().strftime('%d %B %Y')}
"""
    return prompt


# ── Helper: BMI calculation ──────────────────────────────────
def calculate_bmi(weight_kg: float, height_cm: float) -> dict:
    height_m = height_cm / 100
    bmi = round(weight_kg / (height_m ** 2), 1)
    if bmi < 18.5:
        category, color = "Underweight", "#3b82f6"
    elif bmi < 25:
        category, color = "Normal weight", "#22c55e"
    elif bmi < 30:
        category, color = "Overweight", "#f59e0b"
    else:
        category, color = "Obese", "#ef4444"
    return {"bmi": bmi, "category": category, "color": color}


def calculate_tdee(weight_kg: float, height_cm: float, age: int,
                   gender: str, activity: str) -> dict:
    """Harris-Benedict BMR → TDEE."""
    if gender.lower() == "female":
        bmr = 447.593 + (9.247 * weight_kg) + (3.098 * height_cm) - (4.330 * age)
    else:
        bmr = 88.362 + (13.397 * weight_kg) + (4.799 * height_cm) - (5.677 * age)

    activity_map = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very_active": 1.9,
    }
    factor = activity_map.get(activity.lower(), 1.55)
    tdee = round(bmr * factor)
    return {
        "bmr": round(bmr),
        "tdee": tdee,
        "weight_loss": tdee - 500,
        "weight_gain": tdee + 500,
    }


# ── Route: Home ──────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


# ── Route: Chat ──────────────────────────────────────────────
@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_message = data.get("message", "").strip()
        history      = data.get("history", [])
        profile      = data.get("profile", {})

        if not user_message:
            return jsonify({"error": "Empty message"}), 400

        # Build context from user profile
        profile_context = ""
        if profile:
            profile_context = f"""
USER PROFILE:
- Name: {profile.get('name', 'Not provided')}
- Age: {profile.get('age', 'Not provided')} years
- Gender: {profile.get('gender', 'Not provided')}
- Weight: {profile.get('weight', 'Not provided')} kg
- Height: {profile.get('height', 'Not provided')} cm
- Goal: {profile.get('goal', 'Not provided')}
- Diet type: {profile.get('diet_type', 'Not provided')}
- Health conditions: {profile.get('health_conditions', 'None')}
- Allergies: {profile.get('allergies', 'None')}
- Activity level: {profile.get('activity', 'Not provided')}
- Food preferences: {profile.get('food_preferences', 'Not provided')}
"""

        # Compose full prompt
        system_prompt = build_system_prompt()
        history_text  = ""
        for turn in history[-6:]:   # keep last 6 turns for context
            role = "User" if turn["role"] == "user" else "NutriBot"
            history_text += f"{role}: {turn['content']}\n"

        full_prompt = f"""{system_prompt}
{profile_context}
CONVERSATION HISTORY:
{history_text}
User: {user_message}
NutriBot:"""

        model    = get_watsonx_client()
        response = model.generate_text(prompt=full_prompt)
        reply    = response.strip() if isinstance(response, str) else response

        return jsonify({"reply": reply, "timestamp": datetime.now().isoformat()})

    except ValueError as exc:
        return jsonify({"error": str(exc)}), 503
    except Exception as exc:
        app.logger.error("Chat error: %s", exc)
        return jsonify({"error": "Agent unavailable — please try again later."}), 500


# ── Route: Nutrition Plan ────────────────────────────────────
@app.route("/api/nutrition-plan", methods=["POST"])
def nutrition_plan():
    try:
        data   = request.get_json()
        profile = data.get("profile", {})

        prompt = f"""{build_system_prompt()}

Generate a complete 7-day Indian nutrition meal plan for:
- Name: {profile.get('name', 'User')}
- Age: {profile.get('age')} years, {profile.get('gender')}
- Weight: {profile.get('weight')} kg, Height: {profile.get('height')} cm
- Goal: {profile.get('goal', 'Maintain weight')}
- Diet type: {profile.get('diet_type', 'Vegetarian')}
- Activity level: {profile.get('activity', 'Moderate')}
- Health conditions: {profile.get('health_conditions', 'None')}
- Allergies: {profile.get('allergies', 'None')}

Structure the plan as:
Day 1–7, each day having:
- Early Morning (wake-up drink)
- Breakfast with calories
- Mid-Morning Snack
- Lunch with calories
- Evening Snack
- Dinner with calories
- Daily Total Calories & Macros (Protein / Carbs / Fat)

Use Indian dishes and ingredients. Be practical and varied.
"""
        model  = get_watsonx_client()
        result = model.generate_text(prompt=prompt)
        return jsonify({"plan": result.strip(), "generated_at": datetime.now().isoformat()})

    except Exception as exc:
        app.logger.error("Nutrition plan error: %s", exc)
        return jsonify({"error": "Could not generate plan — please try again."}), 500


# ── Route: BMI Calculator ────────────────────────────────────
@app.route("/api/bmi", methods=["POST"])
def bmi_route():
    try:
        data      = request.get_json()
        weight    = float(data["weight"])
        height    = float(data["height"])
        age       = int(data.get("age", 30))
        gender    = data.get("gender", "male")
        activity  = data.get("activity", "moderate")

        bmi_data  = calculate_bmi(weight, height)
        tdee_data = calculate_tdee(weight, height, age, gender, activity)

        # Ask AI for personalised advice
        prompt = f"""{build_system_prompt()}

A {age}-year-old {gender} with BMI {bmi_data['bmi']} ({bmi_data['category']}),
weight {weight} kg, height {height} cm, {activity} activity level, TDEE {tdee_data['tdee']} kcal.

Provide:
1. A brief personalised interpretation of their BMI (2–3 sentences).
2. Three specific, practical nutrition recommendations.
3. One motivational message.
Keep the total under 200 words.
"""
        model  = get_watsonx_client()
        advice = model.generate_text(prompt=prompt)

        return jsonify({**bmi_data, **tdee_data, "advice": advice.strip()})

    except Exception as exc:
        app.logger.error("BMI error: %s", exc)
        return jsonify({"error": "Calculation failed."}), 500


# ── Route: Family Profile ────────────────────────────────────
@app.route("/api/family-plan", methods=["POST"])
def family_plan():
    try:
        data    = request.get_json()
        members = data.get("members", [])

        if not members:
            return jsonify({"error": "No family members provided"}), 400

        members_text = "\n".join(
            f"- {m.get('name')}, {m.get('age')} yrs, {m.get('gender')}, "
            f"goal: {m.get('goal', 'healthy eating')}, "
            f"conditions: {m.get('conditions', 'none')}"
            for m in members
        )

        prompt = f"""{build_system_prompt()}

Create a practical Indian family meal plan for the following members:
{members_text}

Requirements:
- Design meals that work for the whole family (one-pot approach where possible)
- Highlight individual modifications (e.g., less salt for hypertension member)
- Cover Breakfast, Lunch, Dinner + 2 Snacks
- Include estimated calories per person per meal
- Use traditional Indian recipes
- Note any ingredient substitutions for specific health needs
"""
        model  = get_watsonx_client()
        result = model.generate_text(prompt=prompt)
        return jsonify({"family_plan": result.strip()})

    except Exception as exc:
        app.logger.error("Family plan error: %s", exc)
        return jsonify({"error": "Could not generate family plan."}), 500


# ── Route: Quick Calorie Analysis ────────────────────────────
@app.route("/api/calorie-analysis", methods=["POST"])
def calorie_analysis():
    try:
        data      = request.get_json()
        meal_desc = data.get("meal", "").strip()

        if not meal_desc:
            return jsonify({"error": "Please describe the meal"}), 400

        prompt = f"""{build_system_prompt()}

Analyse the following meal/food item and provide a detailed calorie breakdown:
"{meal_desc}"

Return a structured analysis with:
1. Estimated total calories
2. Macronutrient breakdown (Protein / Carbohydrates / Fats / Fibre)
3. Key micronutrients present
4. Healthiness rating (1–10) with brief reasoning
5. One healthier Indian alternative suggestion

Format clearly with numbers and percentages.
"""
        model  = get_watsonx_client()
        result = model.generate_text(prompt=prompt)
        return jsonify({"analysis": result.strip()})

    except Exception as exc:
        app.logger.error("Calorie analysis error: %s", exc)
        return jsonify({"error": "Analysis failed."}), 500


# ── Route: Health check ──────────────────────────────────────
@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "agent": AGENT_INSTRUCTIONS["name"],
        "model": os.getenv("WATSONX_MODEL_ID", "ibm/granite-3-8b-instruct"),
        "timestamp": datetime.now().isoformat(),
    })


# ── Main ─────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_ENV", "development") == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)
