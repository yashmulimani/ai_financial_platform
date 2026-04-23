import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import NEWS_API_KEY

def get_news(query, page_size=10):
    """Fetch news articles. Returns dummy data if API key not set."""
    if NEWS_API_KEY == "YOUR_API_KEY" or not NEWS_API_KEY:
        return [
            {
                'publishedAt': '2024-01-01',
                'title': f'{query} shows strong market performance',
                'description': f'Analysts are bullish on {query} following recent earnings report.'
            },
            {
                'publishedAt': '2024-01-02',
                'title': f'{query} faces regulatory challenges',
                'description': f'Regulatory bodies are looking into {query} business practices.'
            },
            {
                'publishedAt': '2024-01-03',
                'title': f'{query} announces new product launch',
                'description': f'{query} revealed exciting new products expected to boost revenue.'
            },
        ]
    try:
        from newsapi import NewsApiClient
        newsapi = NewsApiClient(api_key=NEWS_API_KEY)
        articles = newsapi.get_everything(q=query, page_size=page_size, language='en')
        return articles['articles']
    except Exception as e:
        print(f"News fetch error: {e}")
        return []