import google.generativeai as genai
from django.conf import settings
import json
import re

genai.configure(api_key=settings.GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")


def generate_day_plan(data):

    prompt = f"""
You are a nutrition planner.

Generate a healthy one-day meal plan.

Family size: {data['family_size']}
Health conditions: {data['health_conditions']}
Foods to avoid: {data['avoid_foods']}

IMPORTANT:
- Return ONLY valid JSON, no explanation, no markdown.
- In the "grocery" list, use SPECIFIC ingredient names (e.g. "Spinach", "Tomato", "Carrot", "Onion" - NOT just "Vegetables").
- Every ingredient used in the meals must appear individually in the grocery list.
- Quantities and prices should be realistic for Indian markets (price in Rs).
- Generate at least 10 grocery items each time which satisfy the family member health conditions.

Format (generate different meals and groceries each time):

{{
 "meals":[
   {{"meal":"Breakfast","name":"Oats with Banana and Almonds","calories":320}},
   {{"meal":"Lunch","name":"Palak Dal with Brown Rice","calories":450}},
   {{"meal":"Dinner","name":"Roti with Paneer Bhurji","calories":400}}
 ],
 "grocery":[
   {{"item":"Oats","quantity":"200g","price_rs":40,"protein":13,"carbs":60,"fat":7}},
   {{"item":"Banana","quantity":"2 pieces","price_rs":20,"protein":1,"carbs":27,"fat":0}},
   {{"item":"Almonds","quantity":"30g","price_rs":50,"protein":6,"carbs":6,"fat":14}},
   {{"item":"Spinach","quantity":"250g","price_rs":25,"protein":3,"carbs":4,"fat":0}},
   {{"item":"Tomato","quantity":"200g","price_rs":20,"protein":1,"carbs":4,"fat":0}},
   {{"item":"Onion","quantity":"150g","price_rs":15,"protein":1,"carbs":9,"fat":0}}
 ]
}}
"""

    try:
        response = model.generate_content(prompt)
        text = response.text

        print("Gemini RAW RESPONSE:")
        print(text)

        # Remove markdown code blocks if present
        text = re.sub(r"```json|```", "", text).strip()

        json_data = json.loads(text)

        return json_data

    except Exception as e:
        print("Gemini parsing error:", e)

        # Fallback data (so UI never breaks)
        return {
            "meals": [
                {"meal": "Breakfast", "name": "Oats with Banana and Almonds", "calories": 320},
                {"meal": "Lunch", "name": "Palak Dal with Brown Rice", "calories": 450},
                {"meal": "Dinner", "name": "Roti with Paneer Bhurji", "calories": 400}
            ],
            "grocery": [
                {"item": "Oats", "quantity": "200g", "price_rs": 40, "protein": 13, "carbs": 60, "fat": 7},
                {"item": "Banana", "quantity": "2 pieces", "price_rs": 20, "protein": 1, "carbs": 27, "fat": 0},
                {"item": "Almonds", "quantity": "30g", "price_rs": 50, "protein": 6, "carbs": 6, "fat": 14},
                {"item": "Spinach", "quantity": "250g", "price_rs": 25, "protein": 3, "carbs": 4, "fat": 0},
                {"item": "Tomato", "quantity": "200g", "price_rs": 20, "protein": 1, "carbs": 4, "fat": 0},
                {"item": "Onion", "quantity": "150g", "price_rs": 15, "protein": 1, "carbs": 9, "fat": 0}
            ]
        }