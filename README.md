# NutriFit AI 2.0

**An Explainable, Budget-Aware and Context-Aware Personalized Nutrition Recommendation System for Indian Diets**

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python)
![scikit-learn](https://img.shields.io/badge/scikit--learn-TFIDF%20%7C%20KMeans-orange?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-Interactive%20App-red?style=flat-square&logo=streamlit)
![Status](https://img.shields.io/badge/Status-Major%20Project%20Complete-brightgreen?style=flat-square)

> **Research-based Major Project (8th Semester)** — Built on the Indian Nutrient Databank (INDB / ICMR-NIN), this system generates personalized, affordable, and nutritionally balanced daily meal plans for Indian diets, with explainable recommendations.

---

## The Problem

Most diet apps give fixed meal plans. They ignore:
- Your **diet type** (veg / egg / non-veg) and food preferences
- Your **daily budget** — healthy food in India is often assumed to be expensive
- Your **goal** (weight loss / maintain / gain), activity level, and calorie needs
- **Why** a meal was recommended

NutriFit AI 2.0 solves this by combining recommendation, optimization, and explainability in one system designed specifically for Indian foods.

---

## Key Features

- **Hybrid Recommender** — TF-IDF content-based filtering + K-Means user clustering (5 clusters) to handle cold-start users
- **Budget Optimizer** — Builds a full day plan (breakfast + lunch + dinner) that balances calories, protein, cost, and variety
- **Explainable AI** — Shows *why* each dish was chosen + counterfactual suggestions ("swap X for Y to save ₹2.16")
- **Interactive Web App** — Colourful Streamlit app with food photos, meal cards, progress bars, weekly plans, and a Dish Explorer
- **Feedback Loop** — Like/Dislike on each meal, saved to `feedback.csv` for future personalization (contextual bandit design)

---

## Results (Evaluation on Synthetic Users)

Evaluated on **600 generated users** (optimized plans tested on 50 users):

| Diet Group | Calorie Adherence | Protein Achieved | Budget Used |
|---|---|---|---|
| Egg | 97.0% | 83.8% | 43.3% |
| Non-Veg | 97.1% | 104.4% | 65.8% |
| Veg | 93.4% | 94.7% | 48.9% |

![Performance Chart](chart_diet_comparison.png)

---

## How It Was Built

1. **Data Cleaning** — Loaded INDB (1,014 dishes). Removed 183 unreliable entries (absurd fat values from frying-oil assumptions, whole-dish units, condiments). Final dataset: **752 dishes** with nutrition per serving.
2. **Diet Tagging** — Derived veg/egg/non-veg tags from *actual ingredients* in `recipes.xlsx` (not just dish names) — caught 160 mislabelled dishes (e.g. pancakes, custards, roghan josh).
3. **Price Estimation** — Estimated cost per serving for 562 dishes with reliable price coverage (≥80%) from 100 ingredient prices.
4. **Synthetic Users** — Generated 600 users with Mifflin-St Jeor calorie targets, protein targets, budgets (₹60–₹400/day), goals, and diets.
5. **Hybrid Model** — 60% content-based (TF-IDF cosine) + 40% collaborative (cluster preference), with hard diet and budget constraints.
6. **Optimizer + Explainability + App** — Multi-objective meal planning, SHAP-style counterfactual explanations, and a Streamlit deployment.

Full cleaning rules and methodology are documented in the code files.

---

## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.11+ |
| Data | Pandas, NumPy, OpenPyXL |
| ML | Scikit-learn (TfidfVectorizer, KMeans, Cosine Similarity) |
| Visualization | Matplotlib, Streamlit charts |
| App | Streamlit |
| Data Source | Indian Nutrient Databank (INDB), ICMR-NIN / IFCT 2017 |

---

## Run the App Locally

```bash
# 1. Clone this repo
git clone https://github.com/shauryarathi-sys/nutrifit-ai.git
cd nutrifit-ai

# 2. Create virtual environment (recommended)
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install pandas numpy scikit-learn matplotlib openpyxl streamlit

# 4. Run the interactive app
python -m streamlit run 13_app_final.py
```

Then open **http://localhost:8501** in your browser.
Select diet, goal, budget and calorie target → click **Generate My Meal Plan**.

> Note: Food photos load from the internet, so keep internet ON for the full colourful experience. Data files (`foods_master.csv`, `users.csv`) must be in the same folder as the app.

---

## Project Structure

```
nutrifit-ai/
├── 13_app_final.py          # Final interactive Streamlit app (START HERE)
├── 04_hybrid_model.py       # Hybrid recommender (TF-IDF + K-Means)
├── 05_budget_optimizer.py   # Daily meal optimizer
├── 06_evaluation.py         # Evaluation on 50 users
├── 07_explainability.py     # Counterfactual explanations
├── 09_charts.py             # Performance chart generation
├── foods_master.csv         # Cleaned dataset: 752 dishes
├── users.csv                # 600 synthetic users
├── evaluation_results.csv   # Evaluation results
├── chart_diet_comparison.png
├── price_template.csv       # Ingredient prices (₹/kg, estimates)
└── README.md
```

---

## Limitations (Honest Disclosure)

- Ingredient prices are **estimated retail values (Dec 2026)** — top items should be verified locally; this is documented in the project report.
- Evaluation uses **synthetic users** plus optimizer testing; real-world validation requires a pilot user study (20–30 participants planned).
- Some deep-fried dishes were excluded because source recipes overstate oil absorption.
- This system is for education only and is **not medical advice**.

---

## Author

**Shaurya Rathi** — [github.com/shauryarathi-sys](https://github.com/shauryarathi-sys)

Major Project (Research Track), 8th Semester. Upgraded from a minor project (K-Means + Random Forest baseline) into a full hybrid, explainable, budget-aware system.

---

*If you found this useful, please ⭐ star the repo!*
