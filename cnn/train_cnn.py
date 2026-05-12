"""
train_cnn.py
────────────
Trains a soil image classifier.

• If TensorFlow is installed → trains a real CNN and saves .h5
• If TensorFlow is NOT installed → trains a colour-histogram RF classifier
  and saves to soil_cnn_model.pkl  (predict_soil.py handles both automatically)

Run from project root:
    python cnn/train_cnn.py
"""
import os, sys
import numpy as np
from PIL import Image

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR    = os.path.dirname(BASE_DIR)
DATASET_DIR = os.path.join(BASE_DIR, "dataset", "train")
H5_PATH     = os.path.join(ROOT_DIR, "models", "soil_cnn_model.h5")
PKL_PATH    = os.path.join(ROOT_DIR, "models", "soil_cnn_model.pkl")

IMG_SIZE     = 128
BATCH_SIZE   = 16
EPOCHS       = 15
SOIL_CLASSES = sorted(["black", "clay", "loamy", "red", "sandy"])

os.makedirs(os.path.join(ROOT_DIR, "models"), exist_ok=True)

print("=" * 50)
print("  Soil Classifier - Training")
print("=" * 50)

def load_images(dataset_dir, img_size):
    X, y = [], []
    for idx, cls in enumerate(SOIL_CLASSES):
        cls_dir = os.path.join(dataset_dir, cls)
        if not os.path.exists(cls_dir):
            print(f"  WARNING: missing folder {cls_dir}")
            continue
        files = [f for f in os.listdir(cls_dir) if f.lower().endswith(('.jpg','.jpeg','.png'))]
        print(f"  {cls}: {len(files)} images")
        for f in files:
            try:
                img = Image.open(os.path.join(cls_dir, f)).convert("RGB").resize((img_size, img_size))
                X.append(np.array(img, dtype=np.float32) / 255.0)
                y.append(idx)
            except Exception as e:
                print(f"    Skip {f}: {e}")
    return np.array(X), np.array(y)

def extract_hist_features(X_imgs):
    feats = []
    for img in X_imgs:
        f = []
        for c in range(3):
            ch = (img[:,:,c].flatten() * 255).astype(np.uint8)
            hist, _ = np.histogram(ch, bins=16, range=(0,255))
            f.extend(hist / (hist.sum() + 1e-9))
            f.append(ch.mean() / 255)
            f.append(ch.std()  / 255)
        feats.append(f)
    return np.array(feats)


print("\n[1/4] Loading images ...")
X, y = load_images(DATASET_DIR, IMG_SIZE)
if len(X) == 0:
    print("ERROR: No images found. Run:  python cnn/generate_sample_images.py")
    sys.exit(1)
print(f"      Loaded {len(X)} images ({len(SOIL_CLASSES)} classes)")

try:
    import tensorflow as tf

    print("\n[2/4] TensorFlow found - training CNN ...")
    num_classes = len(SOIL_CLASSES)
    y_oh = tf.keras.utils.to_categorical(y, num_classes)
    idx = np.random.permutation(len(X))
    X, y_oh = X[idx], y_oh[idx]
    sp = int(len(X) * 0.8)
    X_tr, X_val = X[:sp], X[sp:]
    y_tr, y_val = y_oh[:sp], y_oh[sp:]

    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(IMG_SIZE, IMG_SIZE, 3)),
        tf.keras.layers.Conv2D(32, (3,3), activation="relu", padding="same"),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Conv2D(64, (3,3), activation="relu", padding="same"),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Conv2D(128, (3,3), activation="relu", padding="same"),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(128, activation="relu"),
        tf.keras.layers.Dropout(0.4),
        tf.keras.layers.Dense(num_classes, activation="softmax"),
    ])
    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
    model.summary()

    print("\n[3/4] Training ...")
    history = model.fit(X_tr, y_tr, validation_data=(X_val, y_val),
                        epochs=EPOCHS, batch_size=BATCH_SIZE,
                        callbacks=[tf.keras.callbacks.EarlyStopping(patience=4, restore_best_weights=True)],
                        verbose=1)
    best_val = max(history.history["val_accuracy"])
    print(f"\n      Best val accuracy: {best_val:.4f}")

    print(f"\n[4/4] Saving CNN -> {H5_PATH}")
    model.save(H5_PATH)
    print("      CNN model saved (TensorFlow .h5)\n")

except ImportError:
    import joblib
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score

    print("\n[2/4] TensorFlow not found - using colour-histogram RF classifier ...")
    feats = extract_hist_features(X)
    X_tr, X_te, y_tr, y_te = train_test_split(feats, y, test_size=0.2, random_state=42)

    print("[3/4] Training RandomForest ...")
    clf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
    clf.fit(X_tr, y_tr)
    acc = accuracy_score(y_te, clf.predict(X_te))
    print(f"      Accuracy: {acc*100:.2f}%")

    bundle = {"model": clf, "classes": SOIL_CLASSES, "type": "sklearn_colour_hist"}
    print(f"\n[4/4] Saving -> {PKL_PATH}")
    joblib.dump(bundle, PKL_PATH)
    print("      Soil classifier saved (sklearn .pkl)\n")
