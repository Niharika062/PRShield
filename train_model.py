import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

df = pd.read_csv("dataset.csv")
print("Columns in dataset.csv:", list(df.columns))
print("Null values before cleaning:\n", df.isna().sum())

features = ["files_changed", "lines_added", "lines_deleted"]
X = pd.DataFrame(index=df.index)
for col in features:
    X[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

if "tests_changed" in df.columns:
    X["tests_changed"] = (
        df["tests_changed"].astype(str).str.strip().str.lower().eq("true").astype(int)
    )
else:
    X["tests_changed"] = 0

y = pd.to_numeric(df["buggy"], errors="coerce").fillna(0).astype(int)

if y.nunique() < 2 or len(df) < 10:
    print("Not enough labeled rows or class variety yet (unique y values:", y.value_counts().to_dict(), ")")
else:
    strat = y if y.value_counts().min() >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=strat
    )
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    print(classification_report(y_test, preds, zero_division=0))

    joblib.dump({"model": model, "columns": list(X.columns)}, "model.joblib")
    print("Saved model.joblib")