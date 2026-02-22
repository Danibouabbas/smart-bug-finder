import os
import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score

# ================= PATHS =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_PATH = os.path.join(BASE_DIR, "bug_dataset.csv")
BUG_MODEL_PATH = os.path.join(BASE_DIR, "bug_model.pkl")
SEVERITY_MODEL_PATH = os.path.join(BASE_DIR, "severity_model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "vectorizer.pkl")

# ================= LOAD DATA =================
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["code"] = df["code"].fillna("").astype(str)
    df["bug_type"] = df["bug_type"].fillna("Logic").astype(str)
    df["severity"] = df["severity"].fillna("Medium").astype(str)
    return df

# ================= TRAIN =================
def train_and_save():
    print("Loading dataset...")
    df = load_data()

    X = df["code"].tolist()
    y_type = df["bug_type"]
    y_sev = df["severity"]

    vectorizer = TfidfVectorizer(
        lowercase=False,
        analyzer="word",
        token_pattern=r"[A-Za-z_][A-Za-z0-9_]*|==|!=|<=|>=|\+\+|--|\+=|-=|\*=|/=|&&|\|\||[{}()[\];,.=+\-*/<>]",
        ngram_range=(1, 2),
        max_features=5000,
    )

    print("Vectorizing code...")
    X_vec = vectorizer.fit_transform(X)

    # ---- BUG TYPE MODEL ----
    print("Training bug type model...")
    if y_type.value_counts().min() < 2:
        X_train, X_test, y_train, y_test = train_test_split(
            X_vec, y_type, test_size=0.25, random_state=42
        )
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X_vec, y_type, test_size=0.25, random_state=42, stratify=y_type
        )

    bug_model = MultinomialNB()
    bug_model.fit(X_train, y_train)

    acc_type = accuracy_score(y_test, bug_model.predict(X_test))
    print(f"Bug Type Accuracy: {acc_type:.2f}")

    # ---- SEVERITY MODEL ----
    print("Training severity model...")
    X_train_s, X_test_s, y_train_s, y_test_s = train_test_split(
        X_vec, y_sev, test_size=0.25, random_state=42
    )

    severity_model = MultinomialNB()
    severity_model.fit(X_train_s, y_train_s)

    acc_sev = accuracy_score(y_test_s, severity_model.predict(X_test_s))
    print(f"Severity Accuracy: {acc_sev:.2f}")

    # ---- SAVE MODELS (CRITICAL PART) ----
    print("Saving models...")
    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump(bug_model, BUG_MODEL_PATH)
    joblib.dump(severity_model, SEVERITY_MODEL_PATH)

    print("Models trained and saved successfully")


if __name__ == "__main__":
    train_and_save()
