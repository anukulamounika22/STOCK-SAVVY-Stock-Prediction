import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression


def train_model(filepath):

    df = pd.read_csv(filepath)

    # simple example
    df = df.dropna()

    X = df[["Open","High","Low","Volume"]]
    y = df["Close"]

    X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.2)

    model = LinearRegression()
    model.fit(X_train,y_train)

    accuracy = model.score(X_test,y_test)

    prediction = model.predict([X.iloc[-1]])

    return {
        "accuracy": round(accuracy*100,2),
        "prediction": round(prediction[0],2)
    }