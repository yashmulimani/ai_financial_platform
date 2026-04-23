def simulate_investment(amount, price_today, predicted_price):
    """
    Simulate an investment given current and predicted price.
    Returns future_value, profit, percent_return
    """
    if price_today <= 0:
        raise ValueError("Price today must be greater than 0")
    shares = amount / price_today
    future_value = shares * float(predicted_price)
    profit = future_value - amount
    percent_return = (profit / amount) * 100
    return future_value, profit, percent_return