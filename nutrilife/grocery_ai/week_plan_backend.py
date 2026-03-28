# ── grocery/views.py  (add this view alongside your existing day plan view) ──

import google.generativeai as genai
from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import json, re

genai.configure(api_key=settings.GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")


def generate_week_plan(data):
    """
    Generates a 7-day meal + grocery plan using Gemini.
    `data` should contain: family_size, health_conditions, avoid_foods
    """

    DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    prompt = f"""
You are an expert nutrition planner for Indian families.

Generate a healthy 7-day meal plan (Monday to Sunday).

Family size: {data['family_size']}
Health conditions: {data['health_conditions']}
Foods to avoid: {data['avoid_foods']}

RULES:
- Return ONLY valid JSON. No markdown, no explanation.
- Each day must have Breakfast, Lunch, Snack, and Dinner.
- Meals must be DIFFERENT each day — no repeating the same meal on two days.
- Use SPECIFIC ingredient names in grocery (e.g. "Spinach", not "Vegetables").
- Each day has its own grocery list with realistic Indian market quantities and prices.
- Also include a "weekly_grocery" array — a deduplicated combined list for the whole week.
- Minimum 8 grocery items per day, minimum 20 items in weekly_grocery.
- All prices in INR (₹), realistic for Trichy/Tamil Nadu.
- Respect health conditions and avoid listed foods strictly.

Return this exact JSON structure:

{{
  "days": [
    {{
      "day": "Monday",
      "meals": [
        {{"meal": "Breakfast", "name": "Oats with Banana", "calories": 320}},
        {{"meal": "Lunch",     "name": "Palak Dal Brown Rice", "calories": 480}},
        {{"meal": "Snack",     "name": "Sprouts Chaat", "calories": 180}},
        {{"meal": "Dinner",    "name": "Roti Paneer Bhurji", "calories": 420}}
      ],
      "grocery": [
        {{"item": "Oats",    "quantity": "200g", "price_rs": 40, "protein": 13, "carbs": 60, "fat": 7}},
        {{"item": "Banana",  "quantity": "2 pcs","price_rs": 20, "protein": 1,  "carbs": 27, "fat": 0}},
        {{"item": "Spinach", "quantity": "250g", "price_rs": 25, "protein": 3,  "carbs": 4,  "fat": 0}}
      ]
    }},
    ... (repeat for Tuesday through Sunday)
  ],
  "weekly_grocery": [
    {{"item": "Oats",    "quantity": "1.5kg", "price_rs": 280, "protein": 90, "carbs": 420, "fat": 49}},
    {{"item": "Spinach", "quantity": "1.5kg", "price_rs": 150, "protein": 18, "carbs": 24,  "fat": 0}},
    ... (at least 20 unique items)
  ]
}}

Generate UNIQUE, varied, nutritious meals. Do not repeat the example meals above.
"""

    try:
        response = model.generate_content(prompt)
        text = response.text
        print("Gemini WEEK RAW RESPONSE (first 500 chars):", text[:500])

        # Strip markdown fences
        text = re.sub(r"```json|```", "", text).strip()

        json_data = json.loads(text)
        return json_data

    except Exception as e:
        print("Gemini week parsing error:", e)

        # Fallback — minimal valid structure so UI never breaks
        fallback_meals = [
            {"meal":"Breakfast","name":"Oats with Fruits","calories":320},
            {"meal":"Lunch",    "name":"Dal Chawal",       "calories":450},
            {"meal":"Snack",    "name":"Fruit Bowl",       "calories":150},
            {"meal":"Dinner",   "name":"Roti Sabzi",       "calories":400},
        ]
        fallback_grocery = [
            {"item":"Oats",      "quantity":"200g","price_rs":40,"protein":13,"carbs":60,"fat":7},
            {"item":"Rice",      "quantity":"500g","price_rs":55,"protein":7, "carbs":78,"fat":1},
            {"item":"Dal",       "quantity":"300g","price_rs":60,"protein":22,"carbs":55,"fat":2},
            {"item":"Spinach",   "quantity":"250g","price_rs":25,"protein":3, "carbs":4, "fat":0},
            {"item":"Tomato",    "quantity":"300g","price_rs":30,"protein":1, "carbs":5, "fat":0},
            {"item":"Onion",     "quantity":"300g","price_rs":25,"protein":1, "carbs":9, "fat":0},
            {"item":"Chapati Atta","quantity":"500g","price_rs":45,"protein":12,"carbs":72,"fat":2},
            {"item":"Paneer",    "quantity":"200g","price_rs":90,"protein":14,"carbs":4, "fat":10},
        ]

        days_names = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        return {
            "days": [
                {"day": d, "meals": fallback_meals, "grocery": fallback_grocery}
                for d in days_names
            ],
            "weekly_grocery": [
                {"item":"Oats",        "quantity":"1.4kg","price_rs":280,"protein":91, "carbs":420,"fat":49},
                {"item":"Rice",        "quantity":"3.5kg","price_rs":385,"protein":49, "carbs":546,"fat":7},
                {"item":"Dal",         "quantity":"2.1kg","price_rs":420,"protein":154,"carbs":385,"fat":14},
                {"item":"Spinach",     "quantity":"1.75kg","price_rs":175,"protein":21,"carbs":28, "fat":0},
                {"item":"Tomato",      "quantity":"2.1kg","price_rs":210,"protein":7,  "carbs":35, "fat":0},
                {"item":"Onion",       "quantity":"2.1kg","price_rs":175,"protein":7,  "carbs":63, "fat":0},
                {"item":"Chapati Atta","quantity":"3.5kg","price_rs":315,"protein":84, "carbs":504,"fat":14},
                {"item":"Paneer",      "quantity":"1.4kg","price_rs":630,"protein":98, "carbs":28, "fat":70},
            ]
        }


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def week_plan_view(request):
    """
    POST /api/grocery/week-plan/
    Reads the user's family profiles and generates a 7-day plan.
    """
    from user.models import FamilyMember  # adjust import to your app

    members = FamilyMember.objects.filter(profile=request.user.profile)

    if not members.exists():
        return Response(
            {"error": "No family members found. Please add family members first."},
            status=400
        )

    # Aggregate data across all family members
    family_size = members.count()

    health_conditions = list(set(
        condition
        for m in members
        for condition in (m.health_conditions or [])
    ))

    avoid_foods = list(set(
        food
        for m in members
        for food in (m.dietary_restrictions or [])
    ))

    data = {
        "family_size":       family_size,
        "health_conditions": health_conditions if health_conditions else ["None"],
        "avoid_foods":       avoid_foods       if avoid_foods       else ["None"],
    }

    plan = generate_week_plan(data)
    return Response({"plan": plan})


# ── grocery/urls.py  (add this line) ──
# path("week-plan/", week_plan_view, name="week-plan"),
