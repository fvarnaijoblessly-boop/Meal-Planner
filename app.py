import streamlit as st
from agent import generate_meal_plan

st.set_page_config(
    page_title="AI 7-Day Meal Planner",
    page_icon="🥗",
    layout="wide",
)

if "past_meals" not in st.session_state:
    st.session_state.past_meals = []
if "current_plan" not in st.session_state:
    st.session_state.current_plan = None

st.title("🥗 AI 7-Day Meal Planner")
st.caption("Powered by Gemini 3.5 Flash-Lite, Pydantic, and Streamlit")

with st.sidebar:
    st.header("Your Preferences")

    # 1. Up to 3 Grocery Stores
    stores = st.multiselect(
        "Grocery Stores (Choose up to 3)",
        ["Trader Joe's", "Safeway", "Whole Foods", "Target", "Sprouts", "Costco", "HMart"],
        default=["Trader Joe's"],
        max_selections=3,
    )

    # 2. Dietary Restrictions
    dietary = st.multiselect(
        "Dietary Restrictions",
        [
            "Vegetarian",
            "Vegan",
            "Gluten-Free",
            "Dairy-Free / Lactose Intolerant",
            "Nut Allergy",
            "Shellfish Allergy",
            "Egg Allergy",
            "Halal",
            "Kosher",
        ],
    )

    # 3. Dislikes only (Removed "Foods you like" for better variety)
    dislikes = st.text_area(
        "Foods you dislike (explain why if helpful)",
        placeholder="e.g., no salmon, olives, fish, or overly spicy food...",
    )

    # 4. Budget
    budget = st.number_input(
        "Weekly Budget ($)",
        min_value=30.0,
        max_value=500.0,
        value=120.0,
        step=10.0,
    )

    # 5. Health Goals
    health_goals = st.multiselect(
        "Health Goals",
        [
            "High Protein",
            "Low Calorie",
            "Low Carb",
            "Quick Prep (<20 min)",
            "Balanced Macros",
            "Meal Prep Friendly",
        ],
    )

    generate_btn = st.button("Generate 7-Day Plan", type="primary", use_container_width=True)

    if st.session_state.past_meals:
        st.divider()
        st.caption(f"Tracking {len(st.session_state.past_meals)} past meals to prevent weekly repeats.")
        if st.button("Reset Meal History", use_container_width=True):
            st.session_state.past_meals = []
            st.rerun()

if generate_btn:
    if not stores:
        st.warning("Please select at least 1 grocery store.")
    else:
        with st.spinner("Planning your 21 meals, macros, and itemized grocery list..."):
            try:
                try:
                    secret_key = st.secrets.get("GEMINI_API_KEY")
                except Exception:
                    secret_key = None

                plan = generate_meal_plan(
                    stores=stores,
                    dietary=dietary,
                    dislikes=dislikes,
                    budget=budget,
                    health_goals=health_goals,
                    previous_meals=st.session_state.past_meals,
                    api_key=secret_key,
                )
                st.session_state.current_plan = plan

                new_meals = []
                for day in plan.days:
                    new_meals.extend([day.breakfast.name, day.lunch.name, day.dinner.name])
                st.session_state.past_meals = list(set(st.session_state.past_meals + new_meals))

            except Exception as e:
                st.error(f"Could not generate meal plan: {e}")

plan = st.session_state.current_plan
if plan:
    # Summary Metrics
    col1, col2, col3 = st.columns(3)
    diff = budget - plan.total_estimated_cost
    col1.metric(
        "Estimated Total Cost",
        f"${plan.total_estimated_cost:.2f}",
        delta=f"${diff:.2f} under budget" if diff >= 0 else f"${abs(diff):.2f} over budget",
    )
    col2.metric("Stores Used", len(plan.shopping_list_by_store))
    col3.metric("Unique Meals Tracked", len(st.session_state.past_meals))

    # 7-Day Meal Plan Tabs
    tabs = st.tabs([day.day for day in plan.days])
    for tab, day in zip(tabs, plan.days):
        with tab:
            st.caption(f"Estimated Daily Total: **${day.daily_estimated_cost:.2f}**")
            for meal_type, meal in [
                ("Breakfast", day.breakfast),
                ("Lunch", day.lunch),
                ("Dinner", day.dinner),
            ]:
                with st.expander(
                    f"**{meal_type}: {meal.name}** — ${meal.estimated_cost:.2f} | "
                    f"{meal.calories} kcal | {meal.protein_g}g protein ({meal.store})",
                    expanded=True,
                ):
                    st.write(f"**Ingredients:** {', '.join(meal.ingredients)}")
                    st.caption(f"Prep note: {meal.prep_note}")

    # ---------------------------------------------------------
    # SHOPPING LIST (Numbered 1-x, Quantities, Costs, Download)
    # ---------------------------------------------------------
    st.divider()
    st.subheader("🛒 Consolidated Shopping List")

    download_lines = [
        "7-DAY MEAL PLAN — SHOPPING LIST",
        f"Estimated Total: ${plan.total_estimated_cost:.2f}",
        "=" * 40,
        "",
    ]

    item_num = 1
    shopping_total = 0.0

    for entry in plan.shopping_list_by_store:
        st.markdown(f"### {entry.store}")
        download_lines.append(f"--- {entry.store} ---")
        for s_item in entry.items:
            line_text = f"{item_num}. **{s_item.quantity} — {s_item.item}** (~${s_item.estimated_cost:.2f})"
            st.markdown(line_text)
            download_lines.append(
                f"{item_num}. {s_item.quantity} - {s_item.item} (~${s_item.estimated_cost:.2f})"
            )
            shopping_total += s_item.estimated_cost
            item_num += 1
        download_lines.append("")

    st.caption(f"**Shopping List Subtotal:** ~${shopping_total:.2f}")
    download_lines.append(f"Shopping List Subtotal: ~${shopping_total:.2f}")

    st.download_button(
        label="⬇️ Download Shopping List (.txt)",
        data="\n".join(download_lines),
        file_name="weekly_shopping_list.txt",
        mime="text/plain",
    )

    # ---------------------------------------------------------
    # NUTRITION & MACROS SECTION (Below Shopping List)
    # ---------------------------------------------------------
    st.divider()
    st.subheader("📊 Nutrition & Macros by Meal")

    nutrition_rows = []
    for day in plan.days:
        for meal_type, meal in [
            ("Breakfast", day.breakfast),
            ("Lunch", day.lunch),
            ("Dinner", day.dinner),
        ]:
            nutrition_rows.append({
                "Day": day.day,
                "Meal": meal_type,
                "Dish": meal.name,
                "Calories (kcal)": meal.calories,
                "Protein (g)": meal.protein_g,
                "Carbs (g)": meal.carbs_g,
                "Fat (g)": meal.fat_g,
                "Fiber (g)": meal.fiber_g,
            })

    st.dataframe(nutrition_rows, use_container_width=True, hide_index=True)

    # Weekly Average Daily Macros
    avg_cal = sum(r["Calories (kcal)"] for r in nutrition_rows) / len(plan.days)
    avg_pro = sum(r["Protein (g)"] for r in nutrition_rows) / len(plan.days)
    avg_carb = sum(r["Carbs (g)"] for r in nutrition_rows) / len(plan.days)
    avg_fat = sum(r["Fat (g)"] for r in nutrition_rows) / len(plan.days)
    avg_fib = sum(r["Fiber (g)"] for r in nutrition_rows) / len(plan.days)

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Avg Daily Calories", f"{avg_cal:.0f} kcal")
    m2.metric("Avg Daily Protein", f"{avg_pro:.0f} g")
    m3.metric("Avg Daily Carbs", f"{avg_carb:.0f} g")
    m4.metric("Avg Daily Fat", f"{avg_fat:.0f} g")
    m5.metric("Avg Daily Fiber", f"{avg_fib:.0f} g")

else:
    st.info("Select your preferences in the sidebar and click **Generate 7-Day Plan** to start.")