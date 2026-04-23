import pandas as pd

def clean_stock_data(df):
    """Remove nulls and return clean dataframe."""
    df = df.dropna()
    df.index = pd.to_datetime(df.index)
    return df

def clean_news_data(articles):
    """Extract relevant fields from news articles."""
    cleaned = []
    for article in articles:
        title = article.get('title', '')
        description = article.get('description', '')
        if title and description:
            cleaned.append({
                'date': article.get('publishedAt', ''),
                'title': title,
                'description': description
            })
    return cleaned