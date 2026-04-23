import numpy as np
from sklearn.linear_model import LinearRegression

class StockPredictor:
    def __init__(self):
        self.model = LinearRegression()
        self.trained = False

    def train(self, X_train, y_train):
        X = np.array(X_train).reshape(-1, 1) if X_train.ndim == 1 else X_train
        y = np.array(y_train).flatten()
        self.model.fit(X, y)
        self.trained = True

    def predict(self, X_test):
        if not self.trained:
            raise RuntimeError("Model must be trained before predicting.")
        X = np.array(X_test).reshape(-1, 1) if X_test.ndim == 1 else X_test
        return self.model.predict(X)