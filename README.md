# PhishGuard AI - Extension

Machine-learning phishing URL detector: Chrome extension + Flask API + Random Forest model.

- `extension/`  Chrome extension (Manifest V3)
- `ml-model/`   Feature extraction, model training, Flask API
- `website/`    Web app (coming later)

## Run
1. `cd ml-model && pip install -r requirements.txt`
2. Download the PhiUSIIL dataset CSV into `ml-model/`
3. `python train.py` then `python app.py`
4. Chrome -> chrome://extensions -> Developer mode -> Load unpacked -> choose `extension/`
