
from datetime import datetime

import joblib
import numpy as np
import pandas as pd

from fastapi import FastAPI
from pydantic import BaseModel, Field


# Load trained model and predictor information
bundle = joblib.load("do_model.joblib")

model = bundle["model"]
predictors = bundle["predictors"]

app = FastAPI(
    title="Wells Estuary Dissolved Oxygen Prediction API",
    description="Predicts dissolved oxygen using meteorological conditions and water level.",
    version="1.0"
)


# Input data required for a prediction
class DOInput(BaseModel):

    timestamp: datetime

    WSpd: float = Field(description="Wind speed")
    Wdir: float = Field(ge=0, lt=360, description="Wind direction in degrees")
    ATemp: float = Field(description="Air temperature")
    TotPrcp: float = Field(description="Total precipitation")
    BP: float = Field(description="Barometric pressure")
    RH: float = Field(ge=0, le=100, description="Relative humidity")
    TotPAR: float = Field(description="Total photosynthetically active radiation")
    Level: float = Field(description="Water level")


@app.get("/")
def home():
    return {
        "message": "Wells Estuary DO Prediction API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/predict")
def predict_do(data: DOInput):

    timestamp = pd.Timestamp(data.timestamp)

    # Transform wind direction
    wdir_sin = np.sin(np.deg2rad(data.Wdir))
    wdir_cos = np.cos(np.deg2rad(data.Wdir))

    # Generate time features
    hour = timestamp.hour
    month = timestamp.month
    day_of_year = timestamp.dayofyear

    month_sin = np.sin(2 * np.pi * month / 12)
    month_cos = np.cos(2 * np.pi * month / 12)

    # Assemble predictors in the exact training order
    input_data = pd.DataFrame([{
        'WSpd': data.WSpd,
        'Wdir_sin': wdir_sin,
        'Wdir_cos': wdir_cos,
        'ATemp': data.ATemp,
        'TotPrcp': data.TotPrcp,
        'BP': data.BP,
        'RH': data.RH,
        'TotPAR': data.TotPAR,
        'Hour': hour,
        'Month_sin': month_sin,
        'Month_cos': month_cos,
        'DayOfYear': day_of_year,
        'Level': data.Level
    }])

    input_data = input_data[predictors]

    # Generate prediction
    prediction = model.predict(input_data)[0]

    return {
        "predicted_DO_mg_L": round(float(prediction), 3),
        "unit": "mg/L",
        "timestamp": timestamp.isoformat()
    }
