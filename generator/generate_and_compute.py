"""
HR / People Analytics — Data Generator + Analytics Engine
============================================================

Simulates a 500-person company's workforce over 24 months: hires,
departures (voluntary/involuntary), department, level, compensation,
performance ratings, and a recruiting funnel — then computes the metrics
an HR/People analytics function actually reports on:

  - Headcount trend (hires vs. attrition)
  - Attrition rate (overall, by department, voluntary vs. involuntary)
  - Tenure distribution
  - Compensation equity by gender within role/level
  - Recruiting funnel (applied -> screened -> interviewed -> offered -> hired)
  - Performance rating distribution by department

Writes a single dashboard_data.json consumed by dashboard/app.py.

Usage:
    python generate_and_compute.py
"""

import json
import os
import random

import numpy as np
import pandas as pd

random.seed(23)
np.random.seed(23)

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT_DIR, exist_ok=True)

MONTHS = pd.period_range("2024-01", "2025-12", freq="M")

DEPARTMENTS = {
    "Engineering": {"weight": 0.30, "base_salary": 68000},
    "Sales":        {"weight": 0.18, "base_salary": 52000},
    "Customer Success": {"weight": 0.14, "base_salary": 42000},
    "Product":       {"weight": 0.10, "base_salary": 70000},
    "Marketing":      {"weight": 0.10, "base_salary": 48000},
    "Operations":      {"weight": 0.10, "base_salary": 40000},
    "People/Finance":   {"weight": 0.08, "base_salary": 46000},
}

LEVELS = {
    "Associate": {"weight": 0.35, "multiplier": 0.80},
    "Mid":         {"weight": 0.35, "multiplier": 1.00},
    "Senior":       {"weight": 0.20, "multiplier": 1.35},
    "Lead/Manager":  {"weight": 0.10, "multiplier": 1.75},
}

N_INITIAL_EMPLOYEES = 340
GENDERS = ["Woman", "Man"]  # simplified binary for compensation-equity analysis


def weighted_choice(d):
    return random.choices(list(d.keys()), weights=[v["weight"] for v in d.values()], k=1)[0]


# ---------------------------------------------------------------------------
# 1. Generate employee lifecycle records
# ---------------------------------------------------------------------------
def generate_employees():
    employees = []
    emp_id = 0

    def make_employee(hire_month_idx):
        nonlocal emp_id
        emp_id += 1
        dept = weighted_choice(DEPARTMENTS)
        level = weighted_choice(LEVELS)
        gender = random.choice(GENDERS)
        base = DEPARTMENTS[dept]["base_salary"] * LEVELS[level]["multiplier"]
        # small synthetic pay gap injected deliberately so the equity view has something real to show
        gap_factor = np.random.uniform(0.90, 0.98) if gender == "Woman" else np.random.uniform(0.98, 1.06)
        salary = round(base * gap_factor * np.random.uniform(0.95, 1.08), -2)

        # monthly attrition hazard varies by level (senior/lead stickier) and tenure (highest in first 6 months)
        base_hazard = {"Associate": 0.0125, "Mid": 0.0090, "Senior": 0.0060, "Lead/Manager": 0.0045}[level]
        performance = np.random.choice(["Exceeds", "Meets", "Below"], p=[0.22, 0.66, 0.12])
        # below-performers churn (mostly involuntary) faster
        if performance == "Below":
            base_hazard *= 2.2

        months_employed = []
        m_idx = hire_month_idx
        departed = False
        departure_type = None
        tenure = 0
        while m_idx < len(MONTHS) and not departed:
            tenure += 1
            months_employed.append(str(MONTHS[m_idx]))
            hazard = base_hazard * (1.6 if tenure <= 6 else 1.0)
            if random.random() < hazard:
                departed = True
                # below performers more likely involuntary; others mostly voluntary
                departure_type = "Involuntary" if (performance == "Below" and random.random() < 0.6) else "Voluntary"
            m_idx += 1

        return {
            "employee_id": f"EMP{emp_id:04d}",
            "department": dept,
            "level": level,
            "gender": gender,
            "salary": salary,
            "performance": performance,
            "hire_month": str(MONTHS[hire_month_idx]),
            "months_employed": months_employed,
            "departed": departed,
            "departure_month": months_employed[-1] if departed else None,
            "departure_type": departure_type,
        }

    # initial workforce, hired before the simulation window (tenure already accrued)
    for _ in range(N_INITIAL_EMPLOYEES):
        employees.append(make_employee(0))

    # ongoing hiring over the 24 months (growing company)
    hire_weights = np.linspace(0.8, 1.4, len(MONTHS))
    for m_idx in range(1, len(MONTHS)):
        n_hires = np.random.poisson(9 * hire_weights[m_idx])
        for _ in range(n_hires):
            employees.append(make_employee(m_idx))

    return employees


# ---------------------------------------------------------------------------
# 2. Headcount & attrition trend
# ---------------------------------------------------------------------------
def compute_headcount_trend(employees):
    rows = []
    for m in MONTHS:
        m_str = str(m)
        active = [e for e in employees if m_str in e["months_employed"]]
        hires_this_month = [e for e in employees if e["hire_month"] == m_str]
        departures_this_month = [e for e in employees if e["departure_month"] == m_str]
        rows.append({
            "month": m_str, "headcount": len(active),
            "hires": len(hires_this_month), "departures": len(departures_this_month),
        })
    return rows


def compute_attrition_rate(employees):
    rows = []
    months_list = [str(m) for m in MONTHS]
    for i in range(1, len(months_list)):
        m = months_list[i]
        prev_m = months_list[i - 1]
        active_start = [e for e in employees if prev_m in e["months_employed"]]
        departures = [e for e in active_start if e["departure_month"] == m]
        vol = [d for d in departures if d["departure_type"] == "Voluntary"]
        invol = [d for d in departures if d["departure_type"] == "Involuntary"]
        rows.append({
            "month": m,
            "attrition_rate": round(len(departures) / len(active_start), 4) if active_start else 0,
            "voluntary_rate": round(len(vol) / len(active_start), 4) if active_start else 0,
            "involuntary_rate": round(len(invol) / len(active_start), 4) if active_start else 0,
        })
    return rows


def compute_attrition_by_dept(employees):
    depts = {}
    for e in employees:
        d = e["department"]
        depts.setdefault(d, {"total": 0, "departed": 0})
        depts[d]["total"] += 1
        if e["departed"]:
            depts[d]["departed"] += 1
    rows = [{"department": d, "attrition_rate": round(v["departed"] / v["total"], 4), "headcount": v["total"]}
             for d, v in depts.items()]
    return sorted(rows, key=lambda r: -r["attrition_rate"])


# ---------------------------------------------------------------------------
# 3. Tenure distribution (current active employees)
# ---------------------------------------------------------------------------
def compute_tenure_distribution(employees):
    latest_month = str(MONTHS[-1])
    active = [e for e in employees if latest_month in e["months_employed"]]
    buckets = {"0-6 mo": 0, "6-12 mo": 0, "1-2 yr": 0, "2+ yr": 0}
    for e in active:
        tenure_months = len(e["months_employed"])
        if tenure_months <= 6:
            buckets["0-6 mo"] += 1
        elif tenure_months <= 12:
            buckets["6-12 mo"] += 1
        elif tenure_months <= 24:
            buckets["1-2 yr"] += 1
        else:
            buckets["2+ yr"] += 1
    return [{"bucket": k, "count": v} for k, v in buckets.items()]


# ---------------------------------------------------------------------------
# 4. Compensation equity
# ---------------------------------------------------------------------------
def compute_comp_equity(employees):
    latest_month = str(MONTHS[-1])
    active = [e for e in employees if latest_month in e["months_employed"]]
    df = pd.DataFrame(active)
    rows = []
    for level in LEVELS:
        subset = df[df["level"] == level]
        if subset.empty:
            continue
        women = subset[subset["gender"] == "Woman"]["salary"]
        men = subset[subset["gender"] == "Man"]["salary"]
        if len(women) == 0 or len(men) == 0:
            continue
        rows.append({
            "level": level,
            "women_avg": round(women.mean(), 0),
            "men_avg": round(men.mean(), 0),
            "gap_pct": round((women.mean() - men.mean()) / men.mean(), 4),
            "women_count": int(len(women)),
            "men_count": int(len(men)),
        })
    return rows


# ---------------------------------------------------------------------------
# 5. Performance distribution by department
# ---------------------------------------------------------------------------
def compute_performance_by_dept(employees):
    latest_month = str(MONTHS[-1])
    active = [e for e in employees if latest_month in e["months_employed"]]
    df = pd.DataFrame(active)
    pivot = df.groupby(["department", "performance"]).size().reset_index(name="count")
    return pivot.to_dict(orient="records")


# ---------------------------------------------------------------------------
# 6. Recruiting funnel (synthetic, sized relative to actual hires)
# ---------------------------------------------------------------------------
def compute_recruiting_funnel(employees):
    total_hires = len([e for e in employees if e["hire_month"] != str(MONTHS[0])])  # exclude initial seed
    applied = int(total_hires / 0.018)      # ~1.8% applied->hired conversion, typical for competitive roles
    screened = int(applied * 0.22)
    interviewed = int(screened * 0.45)
    offered = int(interviewed * 0.55)
    hired = total_hires
    return [
        {"stage": "Applied", "count": applied},
        {"stage": "Screened", "count": screened},
        {"stage": "Interviewed", "count": interviewed},
        {"stage": "Offered", "count": offered},
        {"stage": "Hired", "count": hired},
    ]


def compute_headcount_by_dept(employees):
    latest_month = str(MONTHS[-1])
    active = [e for e in employees if latest_month in e["months_employed"]]
    df = pd.DataFrame(active)
    counts = df.groupby("department").size().reset_index(name="headcount")
    return counts.sort_values("headcount", ascending=False).to_dict(orient="records")


def main():
    print("Generating employee lifecycle records...")
    employees = generate_employees()
    print(f"  {len(employees):,} employees simulated (including initial workforce)")

    latest_month = str(MONTHS[-1])
    active_now = [e for e in employees if latest_month in e["months_employed"]]

    dashboard_data = {
        "meta": {
            "generated_at": "2025-12-31",
            "current_headcount": len(active_now),
            "total_hired_ever": len(employees),
            "total_departures": len([e for e in employees if e["departed"]]),
        },
        "headcount_trend": compute_headcount_trend(employees),
        "attrition_rate": compute_attrition_rate(employees),
        "attrition_by_dept": compute_attrition_by_dept(employees),
        "tenure_distribution": compute_tenure_distribution(employees),
        "comp_equity": compute_comp_equity(employees),
        "performance_by_dept": compute_performance_by_dept(employees),
        "recruiting_funnel": compute_recruiting_funnel(employees),
        "headcount_by_dept": compute_headcount_by_dept(employees),
    }

    out_path = os.path.join(OUT_DIR, "dashboard_data.json")
    with open(out_path, "w") as f:
        json.dump(dashboard_data, f, default=str)

    print(f"Wrote {out_path} ({os.path.getsize(out_path)/1024:.1f} KB)")
    print(f"Current headcount: {dashboard_data['meta']['current_headcount']:,}")


if __name__ == "__main__":
    main()
