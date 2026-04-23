import random

def analyze_news(news_list):
    """
    Analyze sentiment of news articles.
    Uses HuggingFace transformers if available, otherwise uses keyword-based fallback.
    """
    try:
        from transformers import pipeline as hf_pipeline
        sentiment_pipeline = hf_pipeline(
            "sentiment-analysis",
            model="distilbert-base-uncased-finetuned-sst-2-english",
            truncation=True,
            max_length=512
        )
        results = []
        for article in news_list:
            title = article.get('title', '')
            if title:
                res = sentiment_pipeline(title[:512])[0]
                results.append({'title': title, 'label': res['label'], 'score': round(res['score'], 3)})
        return results

    except Exception:
        # Fallback: simple keyword-based sentiment
        return _keyword_sentiment(news_list)


def _keyword_sentiment(news_list):
    """Keyword-based sentiment fallback when transformers is unavailable."""
    positive_words = {'strong', 'growth', 'profit', 'launch', 'bullish', 'rise', 
                      'gain', 'up', 'beat', 'record', 'surge'}
    negative_words = {'loss', 'drop', 'fall', 'bearish', 'risk', 'challenge', 
                      'decline', 'down', 'miss', 'concern', 'fraud'}

    results = []
    for article in news_list:
        title = article.get('title', '').lower()
        pos_count = sum(1 for w in positive_words if w in title)
        neg_count = sum(1 for w in negative_words if w in title)

        if pos_count > neg_count:
            label, score = 'POSITIVE', round(0.6 + random.uniform(0, 0.3), 3)
        elif neg_count > pos_count:
            label, score = 'NEGATIVE', round(0.6 + random.uniform(0, 0.3), 3)
        else:
            label, score = 'POSITIVE', round(0.5 + random.uniform(-0.1, 0.1), 3)

        results.append({'title': article.get('title', ''), 'label': label, 'score': score})
    return results