"""
main.py — FastAPI entrypoint
Run: uvicorn backend.main:app --reload   (from project root)
 OR: cd backend && uvicorn main:app --reload
"""
import os, sys

# Make sure project root is on the path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from backend.predict_api import predict_crop

app = FastAPI(title="CropSense AI", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "ok", "message": "CropSense AI API is running. POST to /predict"}

@app.post("/predict")
async def predict(
    image: UploadFile = File(..., description="Soil image (JPG/PNG)"),
    latitude:  float  = Form(..., description="GPS latitude"),
    longitude: float  = Form(..., description="GPS longitude"),
):
    if image.content_type not in ("image/jpeg", "image/png", "image/jpg"):
        raise HTTPException(status_code=400, detail="Only JPG/PNG images are accepted.")
    try:
        image_bytes = await image.read()
        result = await predict_crop(image_bytes, latitude, longitude)
        return result
    except ValueError as e:
        # Soil image validation error
        raise HTTPException(status_code=400, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
