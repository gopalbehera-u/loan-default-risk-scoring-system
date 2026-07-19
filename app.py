"""
Loan Default Risk Scoring System - Streamlit App
Author: Gopal Behera

Run with: streamlit run app.py

Expects these files in the same folder:
    - loan_default_model.pkl
    - scaler.pkl
    - feature_names.json
    - background_data.pkl
    - dashboard_screenshot.png   (optional - screenshot of your Power BI dashboard)
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import matplotlib.pyplot as plt
import os

# --------------------------------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------------------------------
st.set_page_config(
    page_title="Loan Default Risk Scoring System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------------------------------------
# DESIGN SYSTEM — "Ledger" theme
# Deep navy surface, muted gold accent, serif + monospace pairing.
# Built to feel like a bank statement / risk terminal, not a generic dashboard.
# --------------------------------------------------------------------------------
COLORS = {
    "bg": "#0A0E17",
    "surface": "#131826",
    "surface_alt": "#1B2233",
    "border": "#2A3348",
    "gold": "#C9A24B",
    "risk": "#D9534F",
    "safe": "#4F9D69",
    "warn": "#D9A441",
    "text": "#E8ECF4",
    "text_muted": "#8D97AE",
}

CUSTOM_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"] {{
    font-family: 'IBM Plex Sans', sans-serif;
    color: {COLORS['text']};
}}

.stApp {{
    background-color: {COLORS['bg']};
}}

section[data-testid="stSidebar"] {{
    background-color: {COLORS['surface']};
    border-right: 1px solid {COLORS['border']};
}}

/* Headings use the serif display face */
h1, h2, h3 {{
    font-family: 'Fraunces', serif;
    color: {COLORS['text']};
    font-weight: 600;
}}

/* Eyebrow label style */
.eyebrow {{
    font-family: 'IBM Plex Mono', monospace;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    font-size: 0.75rem;
    color: {COLORS['gold']};
    margin-bottom: 0.25rem;
}}

/* Header banner */
.ledger-header {{
    border-bottom: 1px solid {COLORS['border']};
    padding-bottom: 1.25rem;
    margin-bottom: 1.75rem;
}}
.ledger-header h1 {{
    font-size: 2.4rem;
    margin: 0;
}}
.ledger-header p {{
    color: {COLORS['text_muted']};
    font-size: 1rem;
    margin-top: 0.4rem;
}}

/* KPI ledger card */
.ledger-card {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-top: 2px solid {COLORS['gold']};
    border-radius: 4px;
    padding: 1.1rem 1.2rem;
    height: 100%;
}}
.ledger-card .label {{
    font-family: 'IBM Plex Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-size: 0.72rem;
    color: {COLORS['text_muted']};
    margin-bottom: 0.4rem;
}}
.ledger-card .value {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.8rem;
    font-weight: 600;
    color: {COLORS['text']};
    font-variant-numeric: tabular-nums;
}}

/* Section divider with label, like a statement section header */
.section-rule {{
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin: 2rem 0 1rem 0;
}}
.section-rule .line {{
    flex: 1;
    height: 1px;
    background-color: {COLORS['border']};
}}
.section-rule .label {{
    font-family: 'IBM Plex Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-size: 0.75rem;
    color: {COLORS['text_muted']};
    white-space: nowrap;
}}

/* Risk badge pill */
.risk-badge {{
    display: inline-block;
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 600;
    letter-spacing: 0.05em;
    padding: 0.5rem 1rem;
    border-radius: 3px;
    font-size: 0.95rem;
    text-transform: uppercase;
}}
.risk-badge.high {{ background-color: rgba(217,83,79,0.15); color: {COLORS['risk']}; border: 1px solid {COLORS['risk']}; }}
.risk-badge.moderate {{ background-color: rgba(217,164,65,0.15); color: {COLORS['warn']}; border: 1px solid {COLORS['warn']}; }}
.risk-badge.low {{ background-color: rgba(79,157,105,0.15); color: {COLORS['safe']}; border: 1px solid {COLORS['safe']}; }}

/* Custom ledger progress bar (replaces st.progress) */
.ledger-bar-track {{
    width: 100%;
    height: 10px;
    background-color: {COLORS['surface_alt']};
    border: 1px solid {COLORS['border']};
    border-radius: 2px;
    overflow: hidden;
    margin: 0.6rem 0;
}}
.ledger-bar-fill {{
    height: 100%;
    border-radius: 1px;
}}

/* Big probability readout */
.prob-readout {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 3rem;
    font-weight: 600;
    line-height: 1;
    font-variant-numeric: tabular-nums;
}}
.prob-caption {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: {COLORS['text_muted']};
    margin-top: 0.3rem;
}}

/* Buttons */
.stButton > button {{
    font-family: 'IBM Plex Mono', monospace;
    background-color: {COLORS['gold']};
    color: {COLORS['bg']};
    border: none;
    border-radius: 3px;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    font-size: 0.85rem;
    padding: 0.6rem 1.2rem;
}}
.stButton > button:hover {{
    background-color: #b8903f;
    color: {COLORS['bg']};
}}

/* Inputs */
.stNumberInput input, .stSlider {{
    font-family: 'IBM Plex Mono', monospace;
}}

/* Muted body text */
p, li {{
    color: {COLORS['text']};
}}
.muted {{
    color: {COLORS['text_muted']};
}}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def ledger_card(label, value, col):
    """Render a styled KPI card inside a given st.columns() slot."""
    with col:
        st.markdown(f"""
        <div class="ledger-card">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
        </div>
        """, unsafe_allow_html=True)


def section_rule(label):
    """A labeled horizontal divider, styled like a statement section header."""
    st.markdown(f"""
    <div class="section-rule">
        <span class="label">{label}</span>
        <div class="line"></div>
    </div>
    """, unsafe_allow_html=True)


def risk_badge(level):
    text = {"high": "High Risk", "moderate": "Moderate Risk", "low": "Low Risk"}[level]
    return f'<span class="risk-badge {level}">{text}</span>'


def ledger_bar(probability, color):
    pct = min(float(probability), 1.0) * 100
    st.markdown(f"""
    <div class="ledger-bar-track">
        <div class="ledger-bar-fill" style="width:{pct}%; background-color:{color};"></div>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------------------------------------
# LOAD MODEL, SCALER, FEATURE NAMES (cached so it only loads once)
# --------------------------------------------------------------------------------
@st.cache_resource
def load_artifacts():
    model = joblib.load("loan_default_model.pkl")
    scaler = joblib.load("scaler.pkl")
    with open("feature_names.json", "r") as f:
        feature_names = json.load(f)
    background_data = joblib.load("background_data.pkl")
    return model, scaler, feature_names, background_data

try:
    model, scaler, feature_names, background_data = load_artifacts()
    artifacts_loaded = True
except FileNotFoundError:
    artifacts_loaded = False


# --------------------------------------------------------------------------------
# SIDEBAR - NAVIGATION
# --------------------------------------------------------------------------------
st.sidebar.markdown('<div class="eyebrow">Risk Intelligence Platform</div>', unsafe_allow_html=True)
st.sidebar.markdown("## 🏦 Navigation")
page = st.sidebar.radio(
    "Go to",
    ["Overview", "Risk Predictor", "Power BI Dashboard", "About the Project"],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown('<div class="eyebrow">Project</div>', unsafe_allow_html=True)
st.sidebar.markdown("Loan Default Risk Scoring System")
st.sidebar.markdown('<div class="eyebrow" style="margin-top:1rem;">Tech Stack</div>', unsafe_allow_html=True)
st.sidebar.markdown("Python · SQL · Power BI · scikit-learn · MLflow · SHAP")
st.sidebar.markdown("---")
st.sidebar.markdown("[View on GitHub](https://github.com/gopalbehera-u)")


# --------------------------------------------------------------------------------
# PAGE 1: OVERVIEW
# --------------------------------------------------------------------------------
if page == "Overview":
    st.markdown("""
    <div class="ledger-header">
        <div class="eyebrow">Portfolio Risk Summary</div>
        <h1>Loan Default Risk Scoring System</h1>
        <p>An end-to-end pipeline that predicts loan default probability across a
        150,000-applicant portfolio — from raw data to a deployed, explainable
        risk-scoring tool.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    ledger_card("Total Applicants", "150,000", c1)
    ledger_card("Overall Default Rate", "6.68%", c2)
    ledger_card("Model AUC-ROC", "0.860", c3)
    ledger_card("High-Risk Segment Default Rate", "52.76%", c4)

    section_rule("Key Insights")
    st.markdown("""
    - **Credit utilization** is the strongest single risk driver — high utilization (>70%)
      applicants default at **~9x** the rate of low-utilization applicants
    - **Past-due history** is nearly as strong — any past-due history means **~8x** higher default rate
    - **Age and income** are inversely related to risk — younger, lower-income applicants default more often
    - Combining risk factors (past-due + high utilization) identifies an extreme-risk segment
      with a **52.76%** default rate — 8x the portfolio average
    """)

    section_rule("Pipeline Overview")
    st.markdown("""
    1. **EDA & Data Cleaning** — handled missing values, outliers, and known data-quality issues
    2. **Feature Engineering** — created `TotalPastDue`, `IncomePerDependent`, `HasPastDue`, etc.
    3. **SQL Analysis** — 8 analytical queries on a MySQL database (150K rows)
    4. **Power BI Dashboard** — interactive risk segmentation dashboard
    5. **Modeling** — benchmarked 7 classification algorithms
    6. **MLflow** — tracked experiments (params, metrics, model artifacts)
    7. **SHAP** — explainability for every prediction
    8. **Streamlit** — this deployed app
    """)


# --------------------------------------------------------------------------------
# PAGE 2: RISK PREDICTOR
# --------------------------------------------------------------------------------
elif page == "Risk Predictor":
    st.markdown("""
    <div class="ledger-header">
        <div class="eyebrow">Applicant Assessment</div>
        <h1>Loan Default Risk Predictor</h1>
        <p>Enter applicant details to generate a real-time risk score and explanation.</p>
    </div>
    """, unsafe_allow_html=True)

    if not artifacts_loaded:
        st.error(
            "Model files not found. Please make sure `loan_default_model.pkl`, "
            "`scaler.pkl`, `feature_names.json`, and `background_data.pkl` are all "
            "in the same folder as this app."
        )
    else:
        section_rule("Applicant Information")

        col1, col2, col3 = st.columns(3)

        with col1:
            age = st.number_input("Age", min_value=18, max_value=100, value=35)
            monthly_income = st.number_input("Monthly Income ($)", min_value=0, value=5000, step=100)
            dependents = st.number_input("Number of Dependents", min_value=0, max_value=10, value=0)

        with col2:
            revolving_util = st.slider("Credit Utilization Ratio", 0.0, 1.0, 0.3, 0.01)
            debt_ratio = st.number_input("Debt Ratio", min_value=0.0, value=0.3, step=0.01)
            open_credit_lines = st.number_input("Open Credit Lines & Loans", min_value=0, value=5)

        with col3:
            real_estate_loans = st.number_input("Real Estate Loans/Lines", min_value=0, value=1)
            late_30_59 = st.number_input("Times 30-59 Days Late", min_value=0, value=0)
            late_60_89 = st.number_input("Times 60-89 Days Late", min_value=0, value=0)
            late_90 = st.number_input("Times 90+ Days Late", min_value=0, value=0)

        predict_btn = st.button("Predict Risk", type="primary")

        if predict_btn:
            # ---- Build engineered features exactly as in training ----
            total_past_due = late_30_59 + late_60_89 + late_90
            income_per_dependent = monthly_income / (dependents + 1)
            credit_lines_per_loan = open_credit_lines / (real_estate_loans + 1)
            has_past_due = int(total_past_due > 0)

            input_dict = {
                "RevolvingUtilizationOfUnsecuredLines": revolving_util,
                "age": age,
                "NumberOfTime30-59DaysPastDueNotWorse": late_30_59,
                "DebtRatio": debt_ratio,
                "MonthlyIncome": monthly_income,
                "NumberOfOpenCreditLinesAndLoans": open_credit_lines,
                "NumberOfTimes90DaysLate": late_90,
                "NumberRealEstateLoansOrLines": real_estate_loans,
                "NumberOfTime60-89DaysPastDueNotWorse": late_60_89,
                "NumberOfDependents": dependents,
                "TotalPastDue": total_past_due,
                "IncomePerDependent": income_per_dependent,
                "CreditLinesPerLoan": credit_lines_per_loan,
                "HasPastDue": has_past_due,
            }

            # Build dataframe in the exact column order the model expects
            input_df = pd.DataFrame([input_dict])
            input_df = input_df[feature_names]

            # Scale
            input_scaled = scaler.transform(input_df)

            # Predict
            probability = model.predict_proba(input_scaled)[0][1]
            prediction = model.predict(input_scaled)[0]

            if probability >= 0.5:
                level, color = "high", COLORS["risk"]
            elif probability >= 0.2:
                level, color = "moderate", COLORS["warn"]
            else:
                level, color = "low", COLORS["safe"]

            section_rule("Prediction Result")

            res_col1, res_col2 = st.columns([1, 2])

            with res_col1:
                st.markdown(f"""
                <div class="prob-readout" style="color:{color};">{probability*100:.1f}%</div>
                <div class="prob-caption">Default Probability</div>
                <div style="margin-top:0.8rem;">{risk_badge(level)}</div>
                """, unsafe_allow_html=True)

            with res_col2:
                st.markdown('<div class="prob-caption" style="margin-top:0.3rem;">Risk Scale</div>', unsafe_allow_html=True)
                ledger_bar(probability, color)
                st.markdown(f"""
                <p class="muted" style="font-size:0.88rem; margin-top:0.5rem;">
                This score represents the model's estimated probability that this
                applicant will experience serious delinquency within 2 years.
                </p>
                """, unsafe_allow_html=True)

            # ---- SHAP explanation ----
            section_rule("Why Did The Model Predict This?")
            st.markdown(
                '<p class="muted">The chart below shows which factors pushed this '
                'applicant\'s score toward higher risk (red) or lower risk (green).</p>',
                unsafe_allow_html=True
            )

            try:
                # Manual linear SHAP-equivalent calculation (no `shap` package needed).
                # For a linear model, SHAP's contribution is exactly:
                #     coefficient * (feature_value - average_feature_value)
                # This avoids the `shap` package's dependency on `llvmlite`, which has
                # no prebuilt wheels for very new Python versions on some hosts.
                background_mean = background_data.mean(axis=0)
                coefficients = model.coef_[0]
                contributions = coefficients * (input_scaled[0] - background_mean)

                shap_df = pd.DataFrame({
                    "feature": feature_names,
                    "impact": contributions
                })
                shap_df["abs_impact"] = shap_df["impact"].abs()
                shap_df = shap_df.sort_values("abs_impact", ascending=True).tail(10)

                bar_colors = [COLORS["risk"] if val > 0 else COLORS["safe"] for val in shap_df["impact"]]

                plt.rcParams["font.family"] = "monospace"
                fig, ax = plt.subplots(figsize=(8, 5))
                fig.patch.set_facecolor(COLORS["surface"])
                ax.set_facecolor(COLORS["surface"])

                bars = ax.barh(shap_df["feature"], shap_df["impact"], color=bar_colors,
                                edgecolor=COLORS["border"], linewidth=0.6)
                ax.axvline(0, color=COLORS["text_muted"], linewidth=0.8)
                ax.set_xlabel("Contribution to Default Risk (log-odds)", color=COLORS["text"])
                ax.set_title("Top Features Driving This Prediction", color=COLORS["text"], fontsize=12)
                ax.tick_params(colors=COLORS["text_muted"])
                for spine in ax.spines.values():
                    spine.set_color(COLORS["border"])

                x_range = shap_df["impact"].abs().max()
                offset = x_range * 0.05 if x_range > 0 else 0.001
                for bar, val in zip(bars, shap_df["impact"]):
                    label_x = val + offset if val >= 0 else val - offset
                    ha = "left" if val >= 0 else "right"
                    ax.text(label_x, bar.get_y() + bar.get_height()/2, f"{val:.4f}",
                            va="center", ha=ha, fontsize=8, color=COLORS["text"])

                from matplotlib.patches import Patch
                legend_elements = [
                    Patch(facecolor=COLORS["risk"], label="Increases risk"),
                    Patch(facecolor=COLORS["safe"], label="Decreases risk"),
                ]
                legend = ax.legend(handles=legend_elements, loc="lower right",
                                    facecolor=COLORS["surface_alt"], edgecolor=COLORS["border"])
                for text in legend.get_texts():
                    text.set_color(COLORS["text"])

                plt.tight_layout()
                st.pyplot(fig)
                plt.close(fig)
            except Exception as e:
                st.info(f"Explanation could not be generated: {e}")

            with st.expander("See raw input features sent to the model"):
                st.dataframe(input_df.T.rename(columns={0: "Value"}))


# --------------------------------------------------------------------------------
# PAGE 3: POWER BI DASHBOARD
# --------------------------------------------------------------------------------
elif page == "Power BI Dashboard":
    st.markdown("""
    <div class="ledger-header">
        <div class="eyebrow">Portfolio Analytics</div>
        <h1>Power BI Risk Dashboard</h1>
        <p>Interactive dashboard analyzing the same 150,000-applicant portfolio —
        segmented by age, income, credit utilization, and dependents.</p>
    </div>
    """, unsafe_allow_html=True)

    if os.path.exists("dashboard_screenshot.png"):
        st.image("dashboard_screenshot.png", use_container_width=True)
    else:
        st.info(
            "Add a `dashboard_screenshot.png` file (a screenshot of your Power BI report) "
            "to this folder to display it here."
        )

    section_rule("Dashboard Highlights")
    st.markdown("""
    - Portfolio-level KPIs: total applicants, default rate, high-risk segment default rate
    - Default rate breakdowns by age group, income bracket, and credit utilization
    - Drill-down risk segment table (age × income → default rate)
    - Interactive slicers for age group, income bracket, risk status, and dependents
    """)


# --------------------------------------------------------------------------------
# PAGE 4: ABOUT
# --------------------------------------------------------------------------------
elif page == "About the Project":
    st.markdown("""
    <div class="ledger-header">
        <div class="eyebrow">Documentation</div>
        <h1>About This Project</h1>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    An end-to-end data science project predicting loan default risk, built to
    demonstrate skills across the full data lifecycle — from raw data to a
    deployed, explainable ML application.

    **Dataset:** [Give Me Some Credit](https://www.kaggle.com/c/GiveMeSomeCredit) (Kaggle) —
    150,000 loan applicants, binary classification (`SeriousDlqin2yrs`)
    """)

    section_rule("Tech Stack")
    st.markdown("""
    - **Languages/Libraries:** Python, Pandas, NumPy, scikit-learn, XGBoost, LightGBM
    - **Database:** MySQL (SQLAlchemy for Python integration)
    - **Visualization:** Power BI, Matplotlib, Seaborn
    - **ML Ops:** MLflow (experiment tracking), SHAP (explainability)
    - **Deployment:** Streamlit
    """)

    section_rule("Modeling Approach")
    st.markdown("""
    - Benchmarked 7 classification algorithms (Logistic Regression, Decision Tree,
      Random Forest, KNN, SVM, XGBoost, LightGBM)
    - Selected **Logistic Regression** as the final model — best AUC-ROC (0.860) and
      significantly fewer false negatives than tree-based alternatives, which matters
      more than raw F1-score in a credit risk context
    - Tuned hyperparameters via GridSearchCV
    - Tracked all experiments in MLflow
    """)

    section_rule("Key Business Insight")
    st.markdown("""
    Credit utilization and past-due payment history are far stronger predictors of
    default than demographic factors like age or income — reinforcing the value of
    behavioral data in credit risk modeling.
    """)

    section_rule("Author")
    st.markdown("""
    **Gopal Behera** · [LinkedIn](https://www.linkedin.com/in/gopal-behera-01506a3a2/) · [GitHub](https://github.com/gopalbehera-u)
    """)