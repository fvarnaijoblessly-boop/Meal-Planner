import os
from typing import List
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

load_dotenv()

class Meal(BaseModel):
    name: str
    store: str = Field(description="One of the user's selected grocery stores")
    estimated_cost: float
    calories: int
    protein_g: int
    carbs_g: int
    fat_g: int
    fiber_g: int
    ingredients: List[str]
    prep_note: str

class DayPlan(BaseModel):
    day: str = Field(description="Day 1 through Day 7")
    breakfast: Meal
    lunch: Meal
    dinner: Meal
    daily_estimated_cost: float

class ShoppingItem(BaseModel):
    item: str = Field(description="Name of the grocery item")
    quantity: str = Field(description="Exact amount to buy, e.g., '2 yellow onions' or '1 lb chicken breast'")
    estimated_cost: float = Field(description="Estimated cost in USD for that quantity")

class StoreShoppingList(BaseModel):
    store: str = Field(description="Name of the selected grocery store")
    items: List[ShoppingItem]

class WeeklyMealPlan(BaseModel):
    total_estimated_cost: float
    days: List[DayPlan]
    shopping_list_by_store: List[StoreShoppingList]

def generate_meal_plan(
    stores: List[str],
    dietary: List[str],
    dislikes: str,
    budget: float,
    health_goals: List[str],
    previous_meals: List[str],
    api_key: str | None = None,
) -> WeeklyMealPlan:
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("Missing GEMINI_API_KEY. Add it to your .env file or Streamlit Secrets.")

    client = genai.Client(api_key=key)

    prompt = f"""
    Create a creative, varied 7-day meal plan (Breakfast, Lunch, Dinner = 21 meals total).

    USER CONSTRAINTS:
    - Grocery Stores (ONLY use items from these stores): {', '.join(stores)}
    - Dietary Restrictions (STRICT - never violate): {', '.join(dietary) if dietary else 'None'}
    - Health Goals: {', '.join(health_goals) if health_goals else 'Balanced'}
    - Weekly Budget Target: ${budget:.2f} (Aim to stay at or under this total)
    - Foods Disliked / Banned (STRICT - never include): {dislikes or 'None'}

    VARIETY & REPEAT RULES:
    - NO repeat meals on consecutive days or every other day. A maximum of 2 to 3 leftovers/repeats across the entire week is okay.
    - STRICTLY AVOID these meals from previous weeks: {', '.join(previous_meals) if previous_meals else 'None'}

    OUTPUT REQUIREMENTS:
    - Provide realistic grocery cost estimates per meal and per shopping list item.
    - For every meal, include accurate estimates for calories, protein_g, carbs_g, fat_g, and fiber_g.
    - Ensure `daily_estimated_cost` sums the 3 meals for that day.
    - Ensure `total_estimated_cost` sums all 7 days.
    - Group `shopping_list_by_store` cleanly using only the user's selected stores.
    - For every item in `shopping_list_by_store`, specify the exact quantity needed for the whole week (e.g., "2 medium onions", "1.5 lb chicken breast", "16 oz rolled oats") and its estimated_cost.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=WeeklyMealPlan,
            temperature=0.6,
        ),
    )

    return WeeklyMealPlan.model_validate_json(response.text)