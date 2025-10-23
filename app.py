# =====================================================
# Real Madrid Players Sentiment Dashboard — Final Version
# Author: Nimish Mathur
# =====================================================

import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from utils.load_data import load_sentiment_data

# ------------------------------
# PAGE CONFIG
# ------------------------------
st.set_page_config(
    page_title="Real Madrid Players Sentiment Dashboard ⚽",
    page_icon="⚪",
    layout="wide"
)

# ------------------------------
# STYLE
# ------------------------------
st.markdown("""
<style>
.main .block-container {max-width:1250px;}
h1, h2, h3 {font-weight:700; color:#1e3050;}
div[data-testid="stMetricValue"] {font-size:28px;}
.kpi-card {padding:12px; border-radius:16px; border:1px solid #eee; background:#fafafa;}
</style>
""", unsafe_allow_html=True)

# ------------------------------
# HEADER
# ------------------------------
cols_header = st.columns([1, 6])

with cols_header[0]:
    # Use the actual file name you saved in assets/
    if os.path.exists("assets/rm_logo.png"):
        st.image("assets/rm_logo.png", width=90)
    else:
        st.warning("⚠️ Logo not found in assets/rm_logo.png")

with cols_header[1]:
    st.title("Real Madrid Players Sentiment Intelligence Dashboard")
    st.caption("A live-style analytical view of fan sentiment, engagement, and player perception across social media.")


# ------------------------------
# LOAD DATA
# ------------------------------
df = load_sentiment_data()
if df.empty:
    st.error("Dataset not found or empty. Please ensure data/real_madrid_sentiment.csv exists.")
    st.stop()

# ------------------------------
# SIDEBAR FILTERS (Dropdowns)
# ------------------------------
st.sidebar.header("⚙️ Filters")

players = ["All"] + sorted(df["player"].unique().tolist())
selected_player = st.sidebar.selectbox("Player", players)

sentiments = ["All", "Positive", "Neutral", "Negative"]
selected_sentiment = st.sidebar.selectbox("Sentiment Type", sentiments)

min_date, max_date = df["date"].min().date(), df["date"].max().date()
date_range = st.sidebar.date_input("Date Range", [min_date, max_date])

# --- Apply filters ---
filtered = df.copy()
if selected_player != "All":
    filtered = filtered[filtered["player"] == selected_player]
if selected_sentiment != "All":
    filtered = filtered[filtered["sentiment_label"] == selected_sentiment]
filtered = filtered[filtered["date"].dt.date.between(date_range[0], date_range[1])]

if filtered.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# ------------------------------
# HIGH-LEVEL METRICS
# ------------------------------
colA, colB, colC, colD = st.columns(4)
with colA:
    st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
    st.metric("Total Mentions", filtered.shape[0])
    st.markdown("</div>", unsafe_allow_html=True)
with colB:
    st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
    st.metric("Avg Sentiment", round(filtered["sentiment_score"].mean(), 2))
    st.markdown("</div>", unsafe_allow_html=True)
with colC:
    st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
    st.metric("Positive Share", f"{(filtered['sentiment_label'].eq('Positive').mean() * 100).round(1)}%")
    st.markdown("</div>", unsafe_allow_html=True)
with colD:
    st.markdown('<div class="kpi-card">', unsafe_allow_html=True)
    st.metric("Avg Engagement", int(filtered["engagement"].mean()))
    st.markdown("</div>", unsafe_allow_html=True)

st.divider()

# ------------------------------
# LEAGUE-LEVEL INSIGHTS
# ------------------------------
st.subheader("📊 League-Level Summary Insights")

# 7-day change in sentiment
recent_df = df[df["date"] >= (df["date"].max() - pd.Timedelta(days=7))]
recent_avg = recent_df["sentiment_score"].mean()
overall_avg = df["sentiment_score"].mean()
change = recent_avg - overall_avg

trend_icon = "🔺" if change > 0 else "🔻" if change < 0 else "⏸️"
trend_text = "Fan sentiment has improved" if change > 0 else "Fan sentiment has declined" if change < 0 else "Fan sentiment stable"

col1, col2, col3 = st.columns(3)
col1.metric("7-Day Sentiment Avg", round(recent_avg,2), f"{round(change,2)} vs overall")
col2.metric("Most Mentioned Player", df["player"].value_counts().idxmax())
col3.metric("Highest Engagement Player", df.groupby("player")["engagement"].mean().idxmax())

st.caption(f"**Insight:** {trend_icon} {trend_text} in the last week compared to season average.")

st.divider()

# ------------------------------
# TABS
# ------------------------------
tab_trends, tab_analytics, tab_reactions = st.tabs(
    ["📈 Sentiment Trends", "📊 Player Analytics", "💬 Fan Reactions"]
)

# ==============================
# 📈 SENTIMENT TRENDS TAB
# ==============================
with tab_trends:
    st.subheader("📈 Daily Sentiment Trend")

    trend = (
        filtered.groupby(["date","player"])["sentiment_score"]
        .mean()
        .reset_index()
    )
    fig_trend = px.line(
        trend, x="date", y="sentiment_score", color="player",
        markers=True, template="plotly_white"
    )
    fig_trend.update_layout(yaxis_title="Avg Sentiment Score", xaxis_title="Date")
    st.plotly_chart(fig_trend, use_container_width=True)

    st.markdown("### 🔥 Top Trending Players (Sentiment Change)")
    last7 = df[df["date"] >= (df["date"].max() - pd.Timedelta(days=7))]
    change_df = (
        last7.groupby("player")["sentiment_score"].mean()
        - df.groupby("player")["sentiment_score"].mean()
    ).sort_values(ascending=False).reset_index()
    change_df.columns = ["player","sentiment_change"]
    fig_change = px.bar(change_df, x="player", y="sentiment_change",
                        color="sentiment_change", title="7-Day Sentiment Change vs Season Avg",
                        color_continuous_scale="RdYlGn")
    st.plotly_chart(fig_change, use_container_width=True)

# ==============================
# 📊 PLAYER ANALYTICS TAB
# ==============================
with tab_analytics:
    st.subheader("🏅 Player Performance Overview")

    avg_sent = df.groupby("player")["sentiment_score"].mean().sort_values(ascending=False).reset_index()
    avg_eng = df.groupby("player")["engagement"].mean().sort_values(ascending=False).reset_index()

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(px.bar(avg_sent, x="player", y="sentiment_score",
                               color="player", title="Average Sentiment by Player"),
                        use_container_width=True)
    with c2:
        st.plotly_chart(px.bar(avg_eng, x="player", y="engagement",
                               color="player", title="Average Engagement by Player"),
                        use_container_width=True)

    st.markdown("### 📊 Sentiment Volatility (Std Dev)")
    volatility = df.groupby("player")["sentiment_score"].std().sort_values(ascending=False).reset_index()
    volatility.columns = ["player","sentiment_volatility"]
    fig_vol = px.bar(volatility, x="player", y="sentiment_volatility",
                     color="sentiment_volatility", color_continuous_scale="Bluered",
                     title="Most Volatile Players by Sentiment Spread")
    st.plotly_chart(fig_vol, use_container_width=True)

    st.markdown("### 📈 Engagement vs Sentiment Correlation")
    corr = df["sentiment_score"].corr(df["engagement"])
    st.caption(f"Correlation coefficient: **{round(corr,3)}** (closer to 1 means positive link between sentiment & engagement)")
    fig_corr = px.scatter(
        filtered, x="sentiment_score", y="engagement", color="player",
        size="engagement", hover_data=["text"],
        title="Engagement vs Sentiment"
    )
    st.plotly_chart(fig_corr, use_container_width=True)

# ==============================
# 💬 FAN REACTIONS TAB
# ==============================
with tab_reactions:
    st.subheader("💬 Word Cloud of Fan Reactions")
    text_blob = " ".join(filtered["text"].dropna().tolist())
    if text_blob.strip():
        wc = WordCloud(width=1000, height=450, background_color="white").generate(text_blob)
        fig, ax = plt.subplots(figsize=(10,4.5))
        ax.imshow(wc, interpolation="bilinear")
        ax.axis("off")
        st.pyplot(fig, use_container_width=True)
    else:
        st.info("No text data available for this filter.")

    st.subheader("🔝 Most Engaging Posts")
    top_posts = filtered.nlargest(5, "engagement")[["date","player","sentiment_label","engagement","text"]]
    st.dataframe(top_posts, use_container_width=True)
