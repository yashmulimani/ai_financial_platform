def investment_decision(trend, sentiment, rag_data=""):
    """
    Rule-based investment decision.
    trend: 'up' or 'down'
    sentiment: 'positive' or 'negative'
    """
    if trend == "up" and sentiment == "positive":
        return "✅ BUY"
    elif trend == "down" and sentiment == "negative":
        return "🔴 SELL"
    elif trend == "up" and sentiment == "negative":
        return "⚠️ HOLD (mixed signals)"
    elif trend == "down" and sentiment == "positive":
        return "⚠️ HOLD (mixed signals)"
    else:
        return "⚠️ HOLD"


def llm_reasoning(trend, sentiment, rag_data="", confidence=None):
    """
    Generate a human-readable explanation for the investment decision.
    """
    # Fallback rule-based explanation
    if trend == "up" and sentiment == "positive":
        return (f"The stock is showing an upward price trend with positive market sentiment. "
                f"Both technical and sentiment indicators suggest favorable conditions. "
                f"This combination typically signals a good buying opportunity, though past "
                f"performance does not guarantee future results. "
                f"Consider your risk tolerance before investing.")
    elif trend == "down" and sentiment == "negative":
        return (f"The stock is in a downward trend with negative market sentiment. "
                f"Both price action and news sentiment point to bearish conditions. "
                f"It may be wise to avoid or exit positions until conditions improve. "
                f"Monitor for reversal signals before re-entering.")
    elif trend == "up" and sentiment == "negative":
        return (f"The stock price is trending upward, but news sentiment is negative — a conflicting signal. "
                f"This could mean the market hasn't priced in the negative news yet, or sentiment may be overblown. "
                f"A cautious HOLD is recommended until signals align. "
                f"Watch for upcoming news events that could shift the trend.")
    else:
        return (f"The stock is in a downward trend but sentiment remains positive — mixed signals. "
                f"This could indicate a temporary dip or a delayed sentiment reaction. "
                f"Holding current position while monitoring closely is advised. "
                f"Consider dollar-cost averaging if you believe in the long-term story.")