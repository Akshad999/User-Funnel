import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Funnel Drop-off Dashboard", layout="centered")
st.title("User Funnel & Drop-off")

np.random.seed(42)
n_users = 1000
users = pd.DataFrame({
    "user_id": range(1, n_users + 1),
    "platform": np.random.choice(["Android", "iOS"], size=n_users, p=[0.7, 0.3]),
    "source": np.random.choice(["Organic", "Paid"], size=n_users, p=[0.6, 0.4]),
})

# visit -> signup -> add_to_cart -> purchase
p_signup = 0.60
p_add = 0.50
p_purchase = 0.35

users["visit"] = True  # everyone visits
users["signup"] = np.random.rand(n_users) < p_signup
users["add_to_cart"] = users["signup"] & (np.random.rand(n_users) < p_add)
users["purchase"] = users["add_to_cart"] & (np.random.rand(n_users) < p_purchase)

# -----------------------------
# 2) Filters (simple)
# -----------------------------
st.subheader("Filters")
platform_filter = st.multiselect("Platform", ["Android", "iOS"], default=["Android", "iOS"])
source_filter = st.multiselect("Source", ["Organic", "Paid"], default=["Organic", "Paid"])

f = users[users["platform"].isin(platform_filter) & users["source"].isin(source_filter)]

# -----------------------------
# 3) Funnel Table (counts + drop-off)
# -----------------------------
steps = ["visit", "signup", "add_to_cart", "purchase"]

counts = [int(f[step].sum()) for step in steps]

rows = []
for i, step in enumerate(steps):
    if i == 0:
        rows.append({
            "Step": step.replace("_", " ").title(),
            "Users": counts[i],
            "Drop-off": None,
            "Drop-off %": None,
            "Conversion % (from prev)": None
        })
    else:
        drop = counts[i-1] - counts[i]
        drop_pct = (drop / counts[i-1] * 100) if counts[i-1] != 0 else None
        conv_pct = (counts[i] / counts[i-1] * 100) if counts[i-1] != 0 else None

        rows.append({
            "Step": step.replace("_", " ").title(),
            "Users": counts[i],
            "Drop-off": drop,
            "Drop-off %": round(drop_pct, 2) if drop_pct is not None else None,
            "Conversion % (from prev)": round(conv_pct, 2) if conv_pct is not None else None
        })

funnel_df = pd.DataFrame(rows)

overall_conv = (counts[-1] / counts[0] * 100) if counts[0] != 0 else 0

# -----------------------------
# 4) Show KPIs
# -----------------------------
st.subheader("Key Numbers")
c1, c2, c3 = st.columns(3)
c1.metric("Users (Visit)", counts[0])
c2.metric("Users (Purchase)", counts[-1])
c3.metric("Overall Conversion", f"{overall_conv:.2f}%")

# -----------------------------
# 5) Show Table + Simple Chart
# -----------------------------
st.subheader("Funnel Summary")
st.dataframe(funnel_df, use_container_width=True)

st.subheader("Users at each step")
st.bar_chart(pd.DataFrame({"Users": counts}, index=[s.title().replace("_", " ") for s in steps]))

# -----------------------------
# 6) Quick Insight (1 line)
# -----------------------------
st.subheader("Quick Insight")
tmp = funnel_df.dropna(subset=["Drop-off %"])
if not tmp.empty:
    worst_row = tmp.loc[tmp["Drop-off %"].idxmax()]
    st.write(f"Highest drop-off is at **{worst_row['Step']}** with **{worst_row['Drop-off %']}%** drop-off.")
else:
    st.write("Not enough data after filters.")
