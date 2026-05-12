"""
predict_soil.py
───────────────
Predicts soil type from image bytes.
Automatically loads .h5 (TensorFlow CNN) if present, else .pkl (sklearn RF).
"""
import os, sys, io
import numpy as np
from PIL import Image

ROOT_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H5_PATH   = os.path.join(ROOT_DIR, "models", "soil_cnn_model.h5")
PKL_PATH  = os.path.join(ROOT_DIR, "models", "soil_cnn_model.pkl")

SOIL_CLASSES = sorted(["black", "clay", "loamy", "red", "sandy"])

_cache = {}

def _load():
    if "model" in _cache:
        return _cache["type"], _cache["model"]

    if os.path.exists(H5_PATH):
        try:
            import tensorflow as tf
            m = tf.keras.models.load_model(H5_PATH)
            _cache["type"] = "tf"; _cache["model"] = m
            return "tf", m
        except Exception:
            pass

    if os.path.exists(PKL_PATH):
        import joblib
        bundle = joblib.load(PKL_PATH)
        _cache["type"] = "pkl"; _cache["model"] = bundle
        return "pkl", bundle

    raise FileNotFoundError(
        "No soil model found. Run:  python cnn/train_cnn.py"
    )

def _hist_features(img: Image.Image) -> np.ndarray:
    img = img.convert("RGB").resize((64, 64))
    arr = np.array(img, dtype=np.float32)
    feats = []
    for c in range(3):
        ch = (arr[:, :, c].flatten()).astype(np.uint8)
        hist, _ = np.histogram(ch, bins=16, range=(0, 255))
        feats.extend(hist / (hist.sum() + 1e-9))
        feats.append(arr[:, :, c].mean() / 255)
        feats.append(arr[:, :, c].std()  / 255)
    return np.array(feats)

def predict_soil_from_bytes(image_bytes: bytes) -> tuple:
    """Returns (soil_class: str, confidence: float)"""
    kind, model = _load()
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    if kind == "tf":
        arr   = np.array(img.resize((128, 128)), dtype=np.float32) / 255.0
        arr   = np.expand_dims(arr, 0)
        proba = model.predict(arr, verbose=0)[0]
        idx   = int(np.argmax(proba))
        return SOIL_CLASSES[idx], float(proba[idx])
    else:
        feats = _hist_features(img).reshape(1, -1)
        clf   = model["model"]
        proba = clf.predict_proba(feats)[0]
        idx   = int(np.argmax(proba))
        return SOIL_CLASSES[idx], float(proba[idx])

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python predict_soil.py <image_path>")
        sys.exit(1)
    with open(sys.argv[1], "rb") as f:
        data = f.read()
    soil, conf = predict_soil_from_bytes(data)
    print(f"Soil type : {soil}")
    print(f"Confidence: {conf:.4f}")
