# AI Financial Intelligence Platform

## Overview
A modular platform combining ML, RAG, and NLP for financial data analysis, prediction, and explainable investment decisions. Built with Streamlit for an interactive frontend.

## Features
- Stock and news data ingestion
- RAG-based document retrieval
- Stock trend prediction (ML)
- Sentiment analysis (NLP)
- AI decision assistant with LLM reasoning
- Investment simulator
- Multi-page Streamlit UI with sidebar navigation

## Folder Structure
```
ai-financial-platform/
├── data/
├── ingestion/
├── rag/
├── models/
├── agents/
├── utils/
├── frontend/
├── app.py
├── config.py
├── requirements.txt
```

## Setup
1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Add your NewsAPI key in `config.py`.
3. Run the app:
   ```
   streamlit run frontend/main.py
   ```

## Viva Tips
- Combines ML + RAG + NLP
- Provides explainable financial decisions
- Uses real-time + historical data
- Includes simulation + reasoning
