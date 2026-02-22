# SmartBug Finder (Offline NLP + ML) — No API

This is your senior project implementation based on the proposal:
- Web tool to scan source code
- Detect + classify bugs (Syntax / Logic / Security / Performance)
- Predict severity (Low / Medium / High / Critical)
- Give fix recommendations
- Generate reports
- **Works offline — no external AI APIs**

## 1) Install dependencies

```bash
cd bug_scanner
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## 2) Configure MySQL

Edit `config.py` with your DB username/password and database name.

You need tables:
- `users(first_name,last_name,email,password_hash,...)`
- `scans(user_id,input_code,report_id,status,metrics,...)`

(If your schema differs, you can still run the app, but saving scan history may fail.)

## 3) Train the AI models (optional but recommended)

```bash
python ai/train_models.py
```

This creates:
- `ai/vectorizer.pkl`
- `ai/bug_type_model.pkl`
- `ai/severity_model.pkl`

If you don't train first, the app still works using rule-based detection.

## 4) Run the app

```bash
python app.py
```

Open: http://127.0.0.1:5000
