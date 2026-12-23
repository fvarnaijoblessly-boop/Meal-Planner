# AI 7-Day Meal Planner

An interactive web app that generates a personalized 7-day meal plan (21 meals), an itemized grocery list grouped by store, and a full nutrition/macro breakdown using the **Gemini API**, **Pydantic**, and **Streamlit**.

**Live Demo:** [Add your Streamlit Community Cloud URL here after deploying]

## Problem & Goal
Generic meal planners ignore real-world constraints like store availability, weekly budgets, dietary restrictions, and meal fatigue. This tool lets users input their exact constraints and produces a structured, actionable plan with realistic pricing and downloadable grocery lists.

## Tech Stack
* **AI Engine:** Google Gemini (`gemini-3.5-flash-lite` via `google-genai` SDK)
* **Structured Output:** Pydantic schemas (guarantees strict JSON for UI rendering)
* **Frontend & Hosting:** Streamlit & Streamlit Community Cloud
* **Environment Management:** Python 3.12 (`venv`), `python-dotenv`

## Key Features
* **Multi-Store Support:** Choose up to 3 grocery stores (Trader Joe's, Safeway, Whole Foods, etc.) with itemized shopping lists grouped by store.
* **Constraint Enforcement:** Handles dietary restrictions, disliked/banned foods, weekly budgets, and health goals.
* **Anti-Repeat Logic:** Tracks past meals in `st.session_state` to prevent consecutive-day repeats and weekly fatigue.
* **Itemized Grocery List & Export:** Lists exact quantities, estimated costs, and a one-click `.txt` download.
* **Nutrition Dashboard:** Displays calories, protein, carbs, fat, and fiber for every meal plus daily averages.

## Architecture & Engineering Decisions
`User Inputs (Streamlit) → Structured Prompt + Banned Meal History → Gemini 3.5 Flash-Lite + Pydantic Schema → Interactive UI`
* **Why Pydantic:** Forces type-safe JSON so the UI never breaks on unpredictable AI formatting. Replaced `Dict` schemas with `List[StoreShoppingList]` to stay compatible with Gemini Developer API schema rules.
* **Temperature Tuning:** Configured at `0.6` to balance meal creativity/variety with strict budget and allergy compliance.

## Running Locally
```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py