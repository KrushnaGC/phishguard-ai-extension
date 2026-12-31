"""Train and compare 4 classifiers on URL features.
Usage: python train.py [path_to_csv]
Dataset: PhiUSIIL Phishing URL dataset (columns: URL, label; label 1 = legitimate, 0 = phishing).
"""
import sys
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from features import FEATURE_NAMES, extract_features

CSV = sys.argv[1] if len(sys.argv) > 1 else "PhiUSIIL_Phishing_URL_Dataset.csv"

df = pd.read_csv(CSV, usecols=["URL", "label"]).drop_duplicates(subset="URL")
y = (df["label"] == 0).astype(int)  # 1 = phishing, 0 = legitimate
print(f"{len(df)} unique URLs | phishing: {y.sum()} | legitimate: {(1 - y).sum()}")

print("Extracting features (takes a minute for the full dataset)...")
X = pd.DataFrame([extract_features(u) for u in df["URL"]], columns=FEATURE_NAMES)

# Locked test set: used ONLY for the final numbers.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

models = {
    "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "Decision Tree": DecisionTreeClassifier(max_depth=15, random_state=42),
    "Naive Bayes": GaussianNB(),
    "Random Forest": RandomForestClassifier(
        n_estimators=100, max_depth=20, min_samples_leaf=3, n_jobs=-1, random_state=42
    ),
}

rows = []
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    rows.append({
        "model": name,
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred),
        "recall": recall_score(y_test, pred),
        "f1": f1_score(y_test, pred),
    })
    print(f"\n{name}\n confusion matrix [[TN FP] [FN TP]]:\n{confusion_matrix(y_test, pred)}")

results = pd.DataFrame(rows).round(4)
print("\n=== Results on locked test set ===")
print(results.to_string(index=False))
results.to_csv("results.csv", index=False)

rf = models["Random Forest"]
imp = pd.Series(rf.feature_importances_, index=FEATURE_NAMES).sort_values(ascending=False)
print("\nTop features (Random Forest):")
print(imp.head(10).round(4))

joblib.dump(rf, "model.pkl", compress=3)
print("\nSaved model.pkl and results.csv")
