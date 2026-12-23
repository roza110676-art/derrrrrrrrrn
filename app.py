import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Сатылым Dashboard", page_icon="📊", layout="wide")

# 19-тапсырма: дизайн
COLORS = ["#0F766E", "#F59E0B", "#2563EB", "#DB2777", "#7C3AED", "#65A30D"]
st.markdown("""
<style>
h1 {color:#0F766E;}
[data-testid="stMetric"] {border-left:5px solid #0F766E; padding:10px 14px;
    background:rgba(15,118,110,.08); border-radius:6px;}
</style>
""", unsafe_allow_html=True)
st.title("📊 Сатылым Dashboard")

# 1-тапсырма: CSV жүктеу
file = st.file_uploader("CSV файлды жүктеңіз", type="csv")
if file is None:
    st.info("Бағандар: Күні, Тауар, Санат, Қала, Саны, Бағасы")
    st.stop()

try:
    df = pd.read_csv(file, sep=None, engine="python", encoding="utf-8-sig")
except UnicodeDecodeError:
    file.seek(0)
    df = pd.read_csv(file, sep=None, engine="python", encoding="cp1251")
df.columns = df.columns.str.strip()

need = ["Күні", "Тауар", "Санат", "Қала", "Саны", "Бағасы"]
missing = [c for c in need if c not in df.columns]
if missing:
    st.error(f"Бұл бағандар жоқ: {', '.join(missing)}")
    st.stop()

for col in ["Саны", "Бағасы"]:
    text = df[col].astype(str).str.replace(r"\s", "", regex=True).str.replace(",", ".")
    df[col] = pd.to_numeric(text, errors="coerce")
dates = df["Күні"].astype(str).str.strip()
iso = dates.str.match(r"\d{4}-")
df["Күні"] = pd.to_datetime(dates.where(iso), format="mixed", errors="coerce").fillna(
    pd.to_datetime(dates.where(~iso), format="mixed", dayfirst=True, errors="coerce"))
bad = df[need].isna().any(axis=1)
if bad.any():
    st.warning(f"Бос не қате мәні бар {bad.sum()} жол есепке алынбады.")
    df = df[~bad]
if df.empty:
    st.error("Есептейтін дерек жоқ.")
    st.stop()
df["Табыс"] = df["Саны"] * df["Бағасы"]

st.header("Деректер")
st.dataframe(df, width="stretch")              # 1
st.subheader("Алғашқы 10 жол")
st.dataframe(df.head(10), width="stretch")     # 2
st.subheader("Баған атаулары")
st.write(", ".join(df.columns.drop("Табыс")))           # 3

# 11, 12-тапсырма: сүзгілер (төмендегі есептердің бәріне әсер етеді)
st.sidebar.header("Сүзгілер")
cities = st.sidebar.multiselect("Қала", sorted(df["Қала"].unique()))
cats = st.sidebar.multiselect("Санат", sorted(df["Санат"].unique()))
data = df
if cities:
    data = data[data["Қала"].isin(cities)]
if cats:
    data = data[data["Санат"].isin(cats)]
if data.empty:
    st.warning("Бұл сүзгі бойынша дерек жоқ.")
    st.stop()

# 4, 5, 8, 13, 18-тапсырма: KPI
st.header("Негізгі көрсеткіштер")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Жалпы табыс", f"{data['Табыс'].sum():,.0f} ₸")
k2.metric("Жазбалар саны", len(data))
k3.metric("Тауар саны", f"{data['Саны'].sum():,.0f} дана")
k4.metric("Орташа баға", f"{data['Бағасы'].mean():,.0f} ₸")

# 6, 7, 17-тапсырма
top = data.loc[data["Бағасы"].idxmax()]
low = data.loc[data["Бағасы"].idxmin()]
sold = data.groupby("Тауар")["Саны"].sum()
c1, c2, c3 = st.columns(3)
c1.success(f"**Ең қымбат:** {top['Тауар']}, {top['Бағасы']:,.0f} ₸")
c2.info(f"**Ең арзан:** {low['Тауар']}, {low['Бағасы']:,.0f} ₸")
c3.warning(f"**Ең көп сатылған:** {sold.idxmax()}, {sold.max():,.0f} дана")

# 9, 10-тапсырма
st.subheader("50 000 ₸-ден қымбат тауарлар")
st.dataframe(data[data["Бағасы"] > 50000], width="stretch")
st.subheader("Бағасы бойынша кему ретімен")
ordered = data.sort_values("Бағасы", ascending=False)
st.dataframe(ordered, width="stretch")

# 14, 15, 16-тапсырма: диаграммалар
st.header("Диаграммалар")
left, right = st.columns(2)
by_city = data.groupby("Қала", as_index=False)["Табыс"].sum()
left.plotly_chart(px.bar(by_city, x="Қала", y="Табыс", color="Қала",
    color_discrete_sequence=COLORS, title="Қалалар бойынша сатылым"), width="stretch")
by_cat = data.groupby("Санат", as_index=False)["Табыс"].sum()
right.plotly_chart(px.pie(by_cat, names="Санат", values="Табыс",
    color_discrete_sequence=COLORS, title="Санаттар үлесі"), width="stretch")
by_day = data.groupby(data["Күні"].dt.date)["Табыс"].sum().reset_index()
st.plotly_chart(px.line(by_day, x="Күні", y="Табыс", markers=True,
    color_discrete_sequence=COLORS, title="Күндер бойынша сатылым"), width="stretch")

# 20-тапсырма: нәтижені жүктеу
st.download_button("Нәтижені CSV етіп жүктеу",
    ordered.to_csv(index=False).encode("utf-8-sig"), "natije.csv", "text/csv")
