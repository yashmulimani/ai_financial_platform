import os
import sys

# Add project root to sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st
import numpy as np
import pandas as pd

from ingestion.stock import get_stock_data
from ingestion.news import get_news
from utils.cleaning import clean_stock_data, clean_news_data
from models.predictor import StockPredictor
from models.sentiment import analyze_news
from agents.decision import investment_decision, llm_reasoning
from utils.simulator import simulate_investment

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Financial Intelligence Platform",
    page_icon="📈",
    layout="wide"
)

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/color/96/combo-chart.png", width=80)
st.sidebar.title("📊 AI Finance Platform")
page = st.sidebar.selectbox(
    "Navigate to",
    ["🏠 Dashboard", "🔍 Analyzer", "💬 Chat (RAG)", "💰 Simulator"]
)
st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit · yFinance · HuggingFace · scikit-learn")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Dashboard":
    st.title("🏠 Market Dashboard")
    st.markdown("Fetch and visualize real-time stock data.")

    col1, col2 = st.columns([2, 1])
    with col1:
        ticker = st.text_input("Enter Stock Ticker", "TSLA", key="dash_ticker")
    with col2:
        period = st.selectbox("Period", ["1mo", "3mo", "6mo", "1y", "2y"], index=3)

    if st.button("📥 Fetch Data", key="fetch_btn"):
        with st.spinner("Fetching stock data..."):
            try:
                df = get_stock_data(ticker, period=period)
                df = clean_stock_data(df)

                # Metrics row
                latest = float(df['Close'].iloc[-1])
                prev = float(df['Close'].iloc[-2])
                change = latest - prev
                pct = (change / prev) * 100

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Latest Close", f"${latest:.2f}", f"{change:+.2f}")
                m2.metric("% Change", f"{pct:+.2f}%")
                m3.metric("52W High", f"${df['Close'].max():.2f}")
                m4.metric("52W Low", f"${df['Close'].min():.2f}")

                st.subheader("📈 Price History")
                st.line_chart(df['Close'])

                st.subheader("📊 Volume")
                st.bar_chart(df['Volume'])

                with st.expander("📋 Raw Data"):
                    st.dataframe(df.tail(20))

                st.success(f"✅ Data loaded for {ticker.upper()}")
            except Exception as e:
                st.error(f"❌ Error: {e}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2: ANALYZER
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔍 Analyzer":
    st.title("🔍 Stock Analyzer & Predictor")
    st.markdown("Linear regression model trained on historical close prices.")

    ticker = st.text_input("Enter Stock Ticker for Analysis", "TSLA", key="anal_ticker")

    if st.button("🔮 Analyze & Predict", key="analyze_btn"):
        with st.spinner("Running analysis..."):
            try:
                df = get_stock_data(ticker)
                df = clean_stock_data(df)

                close = df['Close'].values
                if len(close) < 60:
                    st.error("Not enough data for prediction (need at least 60 days).")
                    st.stop()

                X = np.arange(len(close)).reshape(-1, 1)
                split = int(len(close) * 0.8)
                X_train, X_test = X[:split], X[split:]
                y_train, y_test = close[:split], close[split:]

                predictor = StockPredictor()
                predictor.train(X_train, y_train)
                predictions = predictor.predict(X_test)

                chart_df = pd.DataFrame({
                    "Actual": pd.Series(y_test, index=df.index[split:]),
                    "Predicted": pd.Series(predictions, index=df.index[split:])
                })
                st.subheader("📈 Actual vs Predicted")
                st.line_chart(chart_df)

                trend = "up" if predictions[-1] > predictions[0] else "down"
                arrow = "⬆️" if trend == "up" else "⬇️"
                st.info(f"{arrow} Predicted trend: **{trend.upper()}**  |  Last predicted close: **${predictions[-1]:.2f}**")

                from sklearn.metrics import mean_absolute_error, r2_score
                mae = mean_absolute_error(y_test, predictions)
                r2 = r2_score(y_test, predictions)
                c1, c2 = st.columns(2)
                c1.metric("Mean Absolute Error", f"${mae:.2f}")
                c2.metric("R² Score", f"{r2:.4f}")

            except Exception as e:
                st.error(f"❌ Error: {e}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3: CHAT (RAG)
# ══════════════════════════════════════════════════════════════════════════════
elif page == "💬 Chat (RAG)":
    st.title("💬 AI Chat — Financial Document Q&A")
    st.markdown("Upload a financial PDF report and ask questions about it.")

    pdf_file = st.file_uploader("📄 Upload a PDF financial report", type=["pdf"])
    query = st.text_input("❓ Ask a question about the document")

    if st.button("🔍 Search Document", key="rag_btn"):
        if not pdf_file:
            st.warning("Please upload a PDF first.")
        elif not query:
            st.warning("Please enter a question.")
        else:
            with st.spinner("Processing document and searching..."):
                try:
                    tmp_path = os.path.join(PROJECT_ROOT, "data", "uploaded_report.pdf")
                    os.makedirs(os.path.dirname(tmp_path), exist_ok=True)
                    with open(tmp_path, "wb") as f:
                        f.write(pdf_file.read())

                    from rag.vector_db import RAGSystem
                    rag = RAGSystem(tmp_path)
                    results = rag.query(query)

                    st.subheader("📌 Relevant Passages Found:")
                    for i, res in enumerate(results):
                        with st.expander(f"Result {i+1}"):
                            st.write(res.page_content)
                    st.success("Done!")
                except Exception as e:
                    st.error(f"❌ RAG Error: {e}")
                    st.info("Tip: Make sure langchain, chromadb, and sentence-transformers are installed.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4: SIMULATOR
# ══════════════════════════════════════════════════════════════════════════════
elif page == "💰 Simulator":
    st.title("💰 Investment Simulator + AI Advisor")

    col1, col2 = st.columns(2)
    with col1:
        ticker = st.text_input("Stock Ticker", "TSLA", key="sim_ticker")
    with col2:
        amount = st.number_input("Investment Amount (₹ or $)", min_value=100.0, value=10000.0, step=500.0)

    if st.button("🚀 Run Full Analysis", key="sim_btn"):
        with st.spinner("Running full analysis pipeline..."):
            try:
                # ── 1. Stock Data ──────────────────────────────────────────
                df = get_stock_data(ticker)
                df = clean_stock_data(df)
                close = df['Close'].values

                st.subheader("📈 Price History")
                st.line_chart(df['Close'])

                # ── 2. Prediction ──────────────────────────────────────────
                X = np.arange(len(close)).reshape(-1, 1)
                split = int(len(close) * 0.8)
                predictor = StockPredictor()
                predictor.train(X[:split], close[:split])
                predicted_price = float(predictor.predict(X[-1:])[0])
                price_today = float(df['Close'].iloc[-1])
                trend = "up" if predicted_price > price_today else "down"

                st.subheader("🔮 Prediction")
                pc1, pc2, pc3 = st.columns(3)
                pc1.metric("Current Price", f"${price_today:.2f}")
                pc2.metric("Predicted Price", f"${predicted_price:.2f}")
                pc3.metric("Trend", "⬆️ UP" if trend == "up" else "⬇️ DOWN")

                # ── 3. Simulation ──────────────────────────────────────────
                future_value, profit, percent_return = simulate_investment(
                    amount, price_today, predicted_price
                )

                st.subheader("💹 Simulation Results")
                s1, s2, s3 = st.columns(3)
                s1.metric("Future Value", f"${future_value:.2f}")
                s2.metric("Profit / Loss", f"${profit:+.2f}")
                s3.metric("% Return", f"{percent_return:+.2f}%")

                # ── 4. News & Sentiment ────────────────────────────────────
                st.subheader("📰 News Sentiment Analysis")
                news = get_news(ticker)
                cleaned_news = clean_news_data(news)

                if cleaned_news:
                    sentiments = analyze_news(cleaned_news)
                    pos = sum(1 for s in sentiments if s['label'] == 'POSITIVE')
                    neg = len(sentiments) - pos
                    overall_sentiment = "positive" if pos >= neg else "negative"

                    sent_col1, sent_col2 = st.columns(2)
                    sent_col1.metric("Positive Articles", pos)
                    sent_col2.metric("Negative Articles", neg)

                    sent_df = pd.DataFrame(sentiments)
                    if 'title' in sent_df.columns:
                        st.dataframe(sent_df[['title', 'label', 'score']], use_container_width=True)

                    badge = "🟢 POSITIVE" if overall_sentiment == "positive" else "🔴 NEGATIVE"
                    st.info(f"Overall Market Sentiment: **{badge}**")
                else:
                    overall_sentiment = "positive"
                    st.warning("No news articles found. Using default sentiment.")

                # ── 5. AI Decision ─────────────────────────────────────────
                st.subheader("🤖 AI Investment Decision")
                rag_context = "No PDF context provided. Decision based on trend and sentiment only."
                decision = investment_decision(trend, overall_sentiment, rag_context)
                explanation = llm_reasoning(trend, overall_sentiment, rag_context)

                if "BUY" in decision:
                    st.success(f"**Recommendation: {decision}**")
                elif "SELL" in decision:
                    st.error(f"**Recommendation: {decision}**")
                else:
                    st.warning(f"**Recommendation: {decision}**")

                with st.expander("📝 Full AI Explanation"):
                    st.write(explanation)

                # ── 6. Log query ───────────────────────────────────────────
                log_path = os.path.join(PROJECT_ROOT, "data", "query_log.txt")
                os.makedirs(os.path.dirname(log_path), exist_ok=True)
                with open(log_path, "a") as f:
                    f.write(f"Ticker={ticker}, Amount={amount}, Decision={decision}, "
                            f"Trend={trend}, Sentiment={overall_sentiment}\n")

            except Exception as e:
                st.error(f"❌ Error during simulation: {e}")
                import traceback
                st.code(traceback.format_exc())