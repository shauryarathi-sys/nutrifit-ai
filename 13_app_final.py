import pandas as pd
import streamlit as st
from itertools import product
import random
import os

st.set_page_config(page_title="NutriFit AI 2.0", page_icon="🥗", layout="wide")

# ONLY style our own banner + cards. Do NOT touch sidebar/widgets/tabs/buttons.
st.markdown("""
<style>
.hero {
    background: linear-gradient(90deg, #EA580C, #DB2777, #7C3AED);
    padding: 24px 28px;
    border-radius: 20px;
    color: white;
    margin-bottom: 16px;
}
.hero h1 { color: white !important; font-size: 36px; margin: 0; }
.hero p { color: white !important; font-size: 16px; margin-top: 6px; }
.food-card {
    background: white;
    border-radius: 18px;
    padding: 16px;
    box-shadow: 0 8px 20px rgba(0,0,0,0.15);
    border-top: 6px solid #F97316;
    text-align: center;
}
.food-card h3 { color: #7C3AED !important; font-size: 19px; margin: 6px 0; }
.food-card p { color: #1F2937 !important; margin: 3px 0; font-size: 15px; }
.pill {
    display: inline-block; background: #DB2777; color: white !important;
    padding: 4px 14px; border-radius: 999px; font-size: 13px; font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

IMAGES = [
    ("biryani|biriyani|pulao|rice", "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=900&q=80&auto=format&fit=crop"),
    ("dosa|idli|uttapam|cheela|chilla", "https://images.unsplash.com/photo-1630383249896-424e482df921?w=900&q=80&auto=format&fit=crop"),
    ("egg|omelette|omlet", "https://images.unsplash.com/photo-1525351484163-7529414344d8?w=900&q=80&auto=format&fit=crop"),
    ("salad|raita|chaat", "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=900&q=80&auto=format&fit=crop"),
    ("soup", "https://images.unsplash.com/photo-1547592166-23ac45744acd?w=900&q=80&auto=format&fit=crop"),
    ("paneer|curry|dal|channa|masala", "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=900&q=80&auto=format&fit=crop"),
    ("chicken|mutton|fish|kebab", "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=900&q=80&auto=format&fit=crop"),
    ("cake|pie|sweet|halwa|burfi|kheer|ice cream|pudding", "https://images.unsplash.com/photo-1551024506-0bccd828d307?w=900&q=80&auto=format&fit=crop"),
    ("tea|coffee|lassi|milkshake|juice", "https://images.unsplash.com/photo-1544145945-f90425340c7e?w=900&q=80&auto=format&fit=crop"),
    ("sandwich|parantha|paratha|bread|pancake", "https://images.unsplash.com/photo-1525351484163-7529414344d8?w=900&q=80&auto=format&fit=crop"),
]
DEFAULT_IMG = "https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=900&q=80&auto=format&fit=crop"
THALI_IMG = "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=1200&q=80&auto=format&fit=crop"

def get_image(dish_name, meal_type=""):
    text = f"{dish_name} {meal_type}".lower()
    for key, url in IMAGES:
        if any(w in text for w in key.split("|")):
            return url
    return DEFAULT_IMG

st.markdown("""
<div class="hero">
<h1>🥗 NutriFit AI 2.0</h1>
<p>Explainable • Budget-Aware • Personalized Indian Meal Plans in Seconds</p>
</div>
""", unsafe_allow_html=True)

st.warning("For education only — this is not medical advice. Please consult a doctor/dietitian for health conditions.")

users = pd.read_csv("users.csv")
dishes = pd.read_csv("foods_master.csv")
dishes = dishes[dishes["reliable_price"].astype(str).isin(["True", "true", "1"])].copy()

# Sidebar - NO custom CSS on this, Streamlit default = always visible
st.sidebar.header("Your Inputs")
diet = st.sidebar.selectbox("Diet", ["veg", "egg", "non-veg"])
goal = st.sidebar.selectbox("Goal", ["lose", "maintain", "gain"])
budget = st.sidebar.slider("Daily Budget (Rs.)", 60, 400, 150)
kcal_target = st.sidebar.slider("Daily Calorie Target", 1200, 3200, 1900)
protein_target = st.sidebar.slider("Daily Protein Target (g)", 35, 120, 65)
st.sidebar.markdown("---")
st.sidebar.write(f"**Diet:** {diet}")
st.sidebar.write(f"**Goal:** {goal}")
st.sidebar.write(f"**Budget:** Rs.{budget}")

if diet == "veg":
    pool = dishes[dishes["diet_final"] == "veg"]
elif diet == "egg":
    pool = dishes[dishes["diet_final"].isin(["veg", "egg"])]
else:
    pool = dishes

def get_candidates(meal_type, target):
    data = pool[pool["meal_type"] == meal_type].copy()
    if len(data) == 0:
        return data
    data["score"] = (data["unit_serving_energy_kcal"] - target).abs() / target + data["cost_per_serving"] / budget * 0.5
    return data.nsmallest(15, "score")

def find_best_plan():
    b_candidates = get_candidates("breakfast", kcal_target * 0.25)
    l_candidates = get_candidates("main", kcal_target * 0.40)
    d_candidates = get_candidates("main", kcal_target * 0.35)
    if len(b_candidates) == 0 or len(l_candidates) == 0:
        return None, False
    best = None; best_score = 999999
    best_any = None; best_any_score = 999999
    for breakfast, lunch, dinner in product(b_candidates.itertuples(), l_candidates.itertuples(), d_candidates.itertuples()):
        if lunch.food_code == dinner.food_code:
            continue
        total_kcal = breakfast.unit_serving_energy_kcal + lunch.unit_serving_energy_kcal + dinner.unit_serving_energy_kcal
        total_protein = breakfast.unit_serving_protein_g + lunch.unit_serving_protein_g + dinner.unit_serving_protein_g
        total_cost = breakfast.cost_per_serving + lunch.cost_per_serving + dinner.cost_per_serving
        score = abs(total_kcal - kcal_target) / kcal_target * 100 + total_cost / budget * 20 - total_protein / protein_target * 10
        if score < best_any_score:
            best_any_score = score
            best_any = (breakfast, lunch, dinner, total_kcal, total_protein, total_cost)
        if total_cost <= budget and total_protein >= protein_target * 0.80 and score < best_score:
            best_score = score
            best = (breakfast, lunch, dinner, total_kcal, total_protein, total_cost)
    return (best if best is not None else best_any), best is not None

def save_feedback(meal, dish_name, action):
    row = pd.DataFrame([{"diet": diet, "goal": goal, "meal": meal, "dish": dish_name, "feedback": action, "time": str(pd.Timestamp.now())}])
    if os.path.exists("feedback.csv"):
        row.to_csv("feedback.csv", mode="a", header=False, index=False)
    else:
        row.to_csv("feedback.csv", index=False)
    st.success(f"Saved: {dish_name} -> {action}")

def show_food_card(col, meal_label, dish):
    with col:
        st.image(get_image(dish.food_name, meal_label), use_container_width=True)
        st.markdown(f"""
        <div class="food-card">
          <span class="pill">{meal_label.upper()}</span>
          <h3>{dish.food_name}</h3>
          <p>{dish.unit_serving_energy_kcal:.0f} kcal • {dish.unit_serving_protein_g:.1f}g protein</p>
          <p><b>Rs.{dish.cost_per_serving:.2f}</b></p>
        </div>
        """, unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["Daily Plan", "Weekly Plan", "Dish Explorer"])

with tab1:
    st.image(THALI_IMG, use_container_width=True, caption="Healthy Indian thali — balanced, colourful and budget-friendly")
    if st.button("Generate My Meal Plan", type="primary"):
        selected, strict_ok = find_best_plan()
        st.session_state["plan"] = selected
        st.session_state["strict_ok"] = strict_ok
    if "plan" in st.session_state and st.session_state["plan"] is not None:
        breakfast, lunch, dinner, total_kcal, total_protein, total_cost = st.session_state["plan"]
        if not st.session_state.get("strict_ok", False):
            st.warning("No plan fully met budget + protein rules. Showing the closest possible plan.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Calories", f"{total_kcal:.0f} kcal", f"Target {kcal_target}")
        c2.metric("Protein", f"{total_protein:.1f} g", f"Target {protein_target} g")
        c3.metric("Total Cost", f"Rs.{total_cost:.2f}", f"Budget Rs.{budget}")
        st.write("**Calorie progress**"); st.progress(min(int(total_kcal / kcal_target * 100), 100))
        st.write("**Protein progress**"); st.progress(min(int(total_protein / protein_target * 100), 100))
        st.write("**Budget used**"); st.progress(min(int(total_cost / budget * 100), 100))
        st.subheader("Your Colourful Meal Cards")
        col_b, col_l, col_d = st.columns(3)
        show_food_card(col_b, "Breakfast", breakfast)
        show_food_card(col_l, "Lunch", lunch)
        show_food_card(col_d, "Dinner", dinner)
        plan_data = pd.DataFrame([
            {"Meal": "Breakfast", "Dish": breakfast.food_name, "Calories": round(breakfast.unit_serving_energy_kcal), "Protein_g": round(breakfast.unit_serving_protein_g, 1), "Cost_Rs": round(breakfast.cost_per_serving, 2)},
            {"Meal": "Lunch", "Dish": lunch.food_name, "Calories": round(lunch.unit_serving_energy_kcal), "Protein_g": round(lunch.unit_serving_protein_g, 1), "Cost_Rs": round(lunch.cost_per_serving, 2)},
            {"Meal": "Dinner", "Dish": dinner.food_name, "Calories": round(dinner.unit_serving_energy_kcal), "Protein_g": round(dinner.unit_serving_protein_g, 1), "Cost_Rs": round(dinner.cost_per_serving, 2)},
        ])
        st.dataframe(plan_data, use_container_width=True, hide_index=True)
        st.bar_chart(plan_data.set_index("Meal")[["Cost_Rs"]])
        st.success(f"This plan uses Rs.{total_cost:.2f} out of Rs.{budget}, gives {total_protein:.1f}g protein, and is close to your {kcal_target} kcal target.")
        st.download_button("Download Plan as CSV", plan_data.to_csv(index=False), "my_meal_plan.csv", "text/csv")
        st.subheader("Do you like this plan?")
        c1, c2, c3 = st.columns(3)
        if c1.button("Like Breakfast", key="like_b"): save_feedback("Breakfast", breakfast.food_name, "like")
        if c2.button("Like Lunch", key="like_l"): save_feedback("Lunch", lunch.food_name, "like")
        if c3.button("Like Dinner", key="like_d"): save_feedback("Dinner", dinner.food_name, "like")
        c4, c5, c6 = st.columns(3)
        if c4.button("Dislike Breakfast", key="dis_b"): save_feedback("Breakfast", breakfast.food_name, "dislike")
        if c5.button("Dislike Lunch", key="dis_l"): save_feedback("Lunch", lunch.food_name, "dislike")
        if c6.button("Dislike Dinner", key="dis_d"): save_feedback("Dinner", dinner.food_name, "dislike")

with tab2:
    st.subheader("7-Day Colourful Weekly Plan")
    if st.button("Generate Weekly Plan", type="primary"):
        b_pool = get_candidates("breakfast", kcal_target * 0.25).head(10)
        m_pool = get_candidates("main", kcal_target * 0.40).head(10)
        rows = []
        for day in range(1, 8):
            b = b_pool.sample(1, random_state=100 + day).iloc[0]
            l = m_pool.sample(1, random_state=200 + day).iloc[0]
            d = m_pool.sample(1, random_state=300 + day).iloc[0]
            rows.append({
                "Day": f"Day {day}", "Breakfast": b["food_name"], "Lunch": l["food_name"], "Dinner": d["food_name"],
                "Calories": round(b["unit_serving_energy_kcal"] + l["unit_serving_energy_kcal"] + d["unit_serving_energy_kcal"]),
                "Protein_g": round(b["unit_serving_protein_g"] + l["unit_serving_protein_g"] + d["unit_serving_protein_g"], 1),
                "Cost_Rs": round(b["cost_per_serving"] + l["cost_per_serving"] + d["cost_per_serving"], 2),
            })
        st.session_state["weekly"] = pd.DataFrame(rows)
    if "weekly" in st.session_state:
        st.dataframe(st.session_state["weekly"], use_container_width=True, hide_index=True)
        st.bar_chart(st.session_state["weekly"].set_index("Day")[["Cost_Rs"]])

with tab3:
    st.subheader("Explore Dishes with Photos")
    search = st.text_input("Search dish name, e.g. dosa, paneer, biryani", "")
    meal_filter = st.selectbox("Meal type filter", ["All", "breakfast", "main", "snack", "sweet", "drink", "side", "soup"])
    filtered = pool.copy()
    if search:
        filtered = filtered[filtered["food_name"].str.contains(search, case=False, na=False)]
    if meal_filter != "All":
        filtered = filtered[filtered["meal_type"] == meal_filter]
    st.write(f"Found **{len(filtered)}** dishes")
    if len(filtered) > 0:
        selected_dish = st.selectbox("Select a dish to see photo + nutrition", sorted(filtered["food_name"].unique())[:200])
        dish_row = filtered[filtered["food_name"] == selected_dish].iloc[0]
        col_img, col_info = st.columns([1, 1])
        with col_img:
            st.image(get_image(selected_dish, dish_row["meal_type"]), use_container_width=True, caption=selected_dish)
        with col_info:
            c1, c2 = st.columns(2)
            c1.metric("Calories", f"{dish_row['unit_serving_energy_kcal']:.0f} kcal")
            c2.metric("Protein", f"{dish_row['unit_serving_protein_g']:.1f} g")
            c3, c4 = st.columns(2)
            c3.metric("Carbs", f"{dish_row['unit_serving_carb_g']:.1f} g")
            c4.metric("Cost", f"Rs.{dish_row['cost_per_serving']:.2f}")
            st.write(f"Meal type: **{dish_row['meal_type']}** | Diet: **{dish_row['diet_final']}** | Serving: **{dish_row['servings_unit']}**")
            macro_df = pd.DataFrame({"Nutrient": ["Protein", "Carbs", "Fat", "Fibre"], "Grams": [dish_row["unit_serving_protein_g"], dish_row["unit_serving_carb_g"], dish_row["unit_serving_fat_g"], dish_row["unit_serving_fibre_g"]]}).set_index("Nutrient")
            st.bar_chart(macro_df)
    st.dataframe(filtered[["food_name", "diet_final", "meal_type", "unit_serving_energy_kcal", "unit_serving_protein_g", "cost_per_serving"]].head(50), use_container_width=True, hide_index=True)
