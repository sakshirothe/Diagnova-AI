from __future__ import annotations

import csv
import json
import uuid
from pathlib import Path
from typing import Literal

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


BASE_DIR = Path(__file__).resolve().parent
SITE_DIR = BASE_DIR.parent / "Diagnova-AI"
CKD_DIR = SITE_DIR / "ckd_data" / "Chronic_Kidney_Disease"
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Diagnova AI Clinical Risk API", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class StrictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CKDRequest(StrictRequest):
    age: float = Field(ge=1, le=120)
    blood_pressure: float = Field(ge=40, le=250)
    specific_gravity: float = Field(ge=1.005, le=1.025)
    albumin: float = Field(ge=0, le=5)
    sugar: float = Field(ge=0, le=5)
    blood_glucose: float = Field(ge=40, le=600)
    blood_urea: float = Field(ge=5, le=400)
    serum_creatinine: float = Field(ge=0.2, le=25)
    hemoglobin: float = Field(ge=3, le=20)
    packed_cell_volume: float = Field(ge=10, le=65)
    red_blood_cell_count: float = Field(ge=1.5, le=8.5)
    egfr: float | None = Field(default=None, ge=1, le=200)
    urine_acr: float | None = Field(default=None, ge=0, le=5000)


class DiabetesRequest(StrictRequest):
    pregnancies: int = Field(ge=0, le=20)
    glucose: float = Field(ge=40, le=400)
    blood_pressure: float = Field(ge=40, le=200)
    skin_thickness: float = Field(ge=0, le=99)
    insulin: float = Field(ge=0, le=900)
    bmi: float = Field(ge=12, le=70)
    diabetes_pedigree_function: float = Field(ge=0.05, le=2.5)
    age: int = Field(ge=18, le=120)


class CVDRequest(StrictRequest):
    age: int = Field(ge=18, le=120)
    gender: Literal["M", "F"]
    chest_pain_type: Literal["TA", "ATA", "NAP", "ASY"]
    resting_bp: float = Field(ge=70, le=240)
    cholesterol: float = Field(ge=80, le=600)
    fasting_blood_sugar: Literal[0, 1]
    resting_ecg: Literal["Normal", "ST", "LVH"]
    max_heart_rate: float = Field(ge=60, le=220)
    exercise_angina: Literal["Y", "N"]
    st_depression: float = Field(ge=-2, le=8)
    st_slope: Literal["Up", "Flat", "Down"]


MODELS: dict[str, Pipeline] = {}
METRICS: dict[str, dict] = {}
FEATURES: dict[str, list[str]] = {}
ASSESSMENTS: list[dict] = []

DISCLAIMER = (
    "This platform is an experimental AI research demonstration. "
    "It does not provide a medical diagnosis. Predictions must not replace professional medical advice."
)


def _pipeline() -> Pipeline:
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
        ("model", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)),
    ])


def _evaluate_and_save(condition: str, features: pd.DataFrame, target: pd.Series) -> None:
    train_x, test_x, train_y, test_y = train_test_split(
        features,
        target,
        test_size=0.20,
        random_state=42,
        stratify=target,
    )
    model = _pipeline()
    model.fit(train_x, train_y)
    predictions = model.predict(test_x)
    probabilities = model.predict_proba(test_x)[:, list(model.classes_).index(1)]
    tn, fp, fn, tp = confusion_matrix(test_y, predictions, labels=[0, 1]).ravel()

    METRICS[condition] = {
        "accuracy": round(float(accuracy_score(test_y, predictions)), 4),
        "precision": round(float(precision_score(test_y, predictions, zero_division=0)), 4),
        "recall": round(float(recall_score(test_y, predictions, zero_division=0)), 4),
        "f1": round(float(f1_score(test_y, predictions, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(test_y, probabilities)), 4),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "test_samples": int(len(test_y)),
        "positive_label": 1,
        "negative_label": 0,
        "data_status": "held-out real dataset",
    }
    MODELS[condition] = model
    FEATURES[condition] = list(features.columns)
    joblib.dump(model, MODEL_DIR / f"{condition}.joblib")
    (MODEL_DIR / f"{condition}_features.json").write_text(
        json.dumps(list(features.columns)), encoding="utf-8"
    )
    (MODEL_DIR / f"{condition}_metrics.json").write_text(
        json.dumps(METRICS[condition]), encoding="utf-8"
    )


def _parse_ckd_arff(path: Path) -> pd.DataFrame:
    names: list[str] = []
    in_data = False
    rows: list[list[str]] = []
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("%"):
                continue
            if line.lower().startswith("@attribute"):
                parts = line.split(None, 2)
                if len(parts) >= 2:
                    names.append(parts[1].strip("'\" "))
            elif line.lower() == "@data":
                in_data = True
            elif in_data:
                values = next(csv.reader([line], skipinitialspace=True))
                cleaned = [value.strip().strip("'\" ") for value in values]
                if len(cleaned) == 26:
                    if cleaned[-1] == "":
                        cleaned.pop()
                    elif cleaned[-1].lower() in ("ckd", "notckd"):
                        cleaned.pop(-2)
                if len(cleaned) == len(names):
                    rows.append(cleaned)
    frame = pd.DataFrame(rows, columns=names)
    for column in frame.columns:
        frame[column] = frame[column].replace("?", np.nan)
    return frame


def _train_models() -> None:
    saved_conditions = ("ckd", "diabetes", "cvd")
    saved_paths = [
        (
            MODEL_DIR / f"{condition}.joblib",
            MODEL_DIR / f"{condition}_features.json",
            MODEL_DIR / f"{condition}_metrics.json",
        )
        for condition in saved_conditions
    ]
    if all(path.exists() for paths in saved_paths for path in paths):
        for condition, (model_path, features_path, metrics_path) in zip(saved_conditions, saved_paths):
            MODELS[condition] = joblib.load(model_path)
            FEATURES[condition] = json.loads(features_path.read_text(encoding="utf-8"))
            METRICS[condition] = json.loads(metrics_path.read_text(encoding="utf-8"))
        return

    pima_path = SITE_DIR / "pima_preview.csv"
    heart_path = SITE_DIR / "heart_preview.csv"
    ckd_path = CKD_DIR / "chronic_kidney_disease_full.arff"

    missing = [str(path) for path in (pima_path, heart_path, ckd_path) if not path.exists()]
    if missing:
        raise RuntimeError("Missing required dataset files: " + ", ".join(missing))

    pima = pd.read_csv(pima_path)
    for column in ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]:
        pima[column] = pima[column].replace(0, np.nan)
    diabetes_features = [
        "Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
        "Insulin", "BMI", "DiabetesPedigreeFunction", "Age",
    ]
    _evaluate_and_save("diabetes", pima[diabetes_features], pima["Outcome"].astype(int))

    heart = pd.read_csv(heart_path)
    cvd_features = [
        "age", "sex", "cp", "trestbps", "chol", "fbs",
        "restecg", "thalach", "exang", "oldpeak", "slope",
    ]
    _evaluate_and_save("cvd", heart[cvd_features], heart["target"].astype(int))

    ckd = _parse_ckd_arff(ckd_path)
    ckd_features = [
        "age", "bp", "sg", "al", "su", "bgr", "bu", "sc",
        "hemo", "pcv", "rbcc",
    ]
    ckd.rename(columns={
        "bp": "blood_pressure", "sg": "specific_gravity", "al": "albumin",
        "su": "sugar", "bgr": "blood_glucose", "bu": "blood_urea",
        "sc": "serum_creatinine", "hemo": "hemoglobin",
        "pcv": "packed_cell_volume", "rbcc": "red_blood_cell_count",
    }, inplace=True)
    ckd_features = [
        "age", "blood_pressure", "specific_gravity", "albumin", "sugar",
        "blood_glucose", "blood_urea", "serum_creatinine", "hemoglobin",
        "packed_cell_volume", "red_blood_cell_count",
    ]
    ckd_numeric = ckd[ckd_features].apply(pd.to_numeric, errors="coerce")
    ckd_target = (ckd["class"].astype(str).str.lower() == "ckd").astype(int)
    _evaluate_and_save("ckd", ckd_numeric, ckd_target)


try:
    _train_models()
except Exception as exc:
    raise RuntimeError(f"Unable to train real Diagnova AI models: {exc}") from exc


def _category(probability: float) -> str:
    if probability < 0.35:
        return "Low model-estimated risk"
    if probability < 0.65:
        return "Moderate model-estimated risk"
    return "High model-estimated risk"


def _positive_probability(condition: str, frame: pd.DataFrame) -> tuple[int, float]:
    model = MODELS[condition]
    positive_index = list(model.classes_).index(1)
    probability = float(model.predict_proba(frame)[0][positive_index])
    predicted = int(probability >= 0.5)
    return predicted, probability


def _contributions(condition: str, frame: pd.DataFrame) -> list[dict]:
    model = MODELS[condition]
    imputer = model.named_steps["imputer"]
    scaler = model.named_steps["scale"]
    classifier = model.named_steps["model"]
    transformed = imputer.transform(frame)
    scaled = scaler.transform(transformed)
    coefficients = classifier.coef_[0]
    feature_names = FEATURES[condition]
    values = [
        {
            "feature": feature_names[index],
            "value": float(frame.iloc[0, index]),
            "contribution": float(coefficients[index] * scaled[0, index]),
        }
        for index in range(len(feature_names))
    ]
    return sorted(values, key=lambda item: abs(item["contribution"]), reverse=True)


def _egfr_category(egfr: float) -> str:
    if egfr >= 90:
        return "G1"
    if egfr >= 60:
        return "G2"
    if egfr >= 45:
        return "G3a"
    if egfr >= 30:
        return "G3b"
    if egfr >= 15:
        return "G4"
    return "G5"


def _acr_category(acr: float) -> str:
    if acr < 30:
        return "A1"
    if acr <= 300:
        return "A2"
    return "A3"


@app.get("/health")
@app.get("/api/v1/health")
def health() -> dict:
    return {
        "status": "ok",
        "models": sorted(MODELS),
        "dataset_status": "real datasets loaded",
    }


@app.get("/models/metrics")
@app.get("/api/v1/metrics")
def all_metrics() -> dict:
    return METRICS


@app.get("/models/metrics/{condition}")
@app.get("/api/v1/metrics/{condition}")
def metrics(condition: Literal["ckd", "diabetes", "cvd", "cardiovascular"]) -> dict:
    if condition == "cardiovascular":
        condition = "cvd"
    if condition not in METRICS:
        raise HTTPException(status_code=404, detail="Model metrics not found")
    model_names = {
        "ckd": "Logistic Regression CKD",
        "diabetes": "Logistic Regression Diabetes",
        "cvd": "Logistic Regression Cardiovascular",
    }
    return {"condition": condition, "model": model_names[condition], **METRICS[condition]}


@app.post("/predict/ckd")
@app.post("/api/v1/predict/ckd")
def predict_ckd(payload: CKDRequest) -> dict:
    values = payload.model_dump(exclude={"egfr", "urine_acr"})
    names = ["age", "blood_pressure", "specific_gravity", "albumin", "sugar",
             "blood_glucose", "blood_urea", "serum_creatinine", "hemoglobin",
             "packed_cell_volume", "red_blood_cell_count"]
    frame = pd.DataFrame([[values[name] for name in names]], columns=names)
    predicted, probability = _positive_probability("ckd", frame)
    contributions = _contributions("ckd", frame)
    clinical_context = None
    if payload.egfr is not None or payload.urine_acr is not None:
        parts = []
        if payload.egfr is not None:
            parts.append(f"eGFR category {_egfr_category(payload.egfr)}")
        if payload.urine_acr is not None:
            parts.append(f"Urine ACR category {_acr_category(payload.urine_acr)}")
        clinical_context = ", ".join(parts)
    result = {
        "case_id": f"DGN-{uuid.uuid4().hex[:8].upper()}",
        "condition": "Chronic Kidney Disease",
        "predicted_class": "Positive" if predicted else "Negative",
        "probability": round(probability, 4),
        "probability_available": True,
        "category": _category(probability),
        "model": "Logistic Regression CKD (real CKD ARFF dataset)",
        "contributions": contributions,
        "important_parameters": values,
        "clinical_context": clinical_context,
        "explanation": "This result is based on the trained CKD model; eGFR and urine ACR alone do not establish CKD and were not used as model features.",
        "limitations": "CKD requires persistent kidney abnormalities for at least 3 months or other evidence of kidney damage. This is not a diagnosis.",
        "disclaimer": DISCLAIMER,
    }
    ASSESSMENTS.insert(0, result)
    return result


@app.post("/predict/diabetes")
@app.post("/api/v1/predict/diabetes")
def predict_diabetes(payload: DiabetesRequest) -> dict:
    names = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
             "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"]
    frame = pd.DataFrame([[payload.pregnancies, payload.glucose, payload.blood_pressure,
                           payload.skin_thickness, payload.insulin, payload.bmi,
                           payload.diabetes_pedigree_function, payload.age]], columns=names)
    predicted, probability = _positive_probability("diabetes", frame)
    contributions = _contributions("diabetes", frame)
    if payload.glucose < 100:
        fasting = "normal fasting glucose range"
    elif payload.glucose <= 125:
        fasting = "prediabetes fasting glucose range"
    else:
        fasting = "diabetes-range fasting glucose"
    hba1c_reference = "Clinical HbA1c reference: <5.7% normal, 5.7-6.4% prediabetes, >=6.5% diabetes."
    result = {
        "case_id": f"DGN-{uuid.uuid4().hex[:8].upper()}",
        "condition": "Type 2 Diabetes",
        "predicted_class": "Positive" if predicted else "Negative",
        "probability": round(probability, 4),
        "probability_available": True,
        "category": _category(probability),
        "model": "Logistic Regression Diabetes (Pima real dataset)",
        "contributions": contributions,
        "important_parameters": payload.model_dump(),
        "clinical_context": fasting,
        "explanation": f"The model prediction is separate from clinical ranges. {hba1c_reference}",
        "limitations": "The Pima model uses the supplied 2-hour/OGTT-style glucose dataset variable and does not directly diagnose diabetes from HbA1c or glucose alone.",
        "disclaimer": DISCLAIMER,
    }
    ASSESSMENTS.insert(0, result)
    return result


def _cvd_frame(payload: CVDRequest) -> pd.DataFrame:
    names = ["age", "sex", "cp", "trestbps", "chol", "fbs",
             "restecg", "thalach", "exang", "oldpeak", "slope"]
    return pd.DataFrame([[
        payload.age,
        1 if payload.gender == "M" else 0,
        {"TA": 3, "ATA": 2, "NAP": 1, "ASY": 0}[payload.chest_pain_type],
        payload.resting_bp,
        payload.cholesterol,
        payload.fasting_blood_sugar,
        {"Normal": 0, "ST": 1, "LVH": 2}[payload.resting_ecg],
        payload.max_heart_rate,
        1 if payload.exercise_angina == "Y" else 0,
        payload.st_depression,
        {"Up": 2, "Flat": 1, "Down": 0}[payload.st_slope],
    ]], columns=names)


@app.post("/predict/cardiovascular")
@app.post("/predict/cvd")
@app.post("/api/v1/predict/cvd")
@app.post("/api/v1/predict/cardiovascular")
def predict_cardiovascular(payload: CVDRequest) -> dict:
    frame = _cvd_frame(payload)
    predicted, probability = _positive_probability("cvd", frame)
    contributions = _contributions("cvd", frame)
    result = {
        "case_id": f"DGN-{uuid.uuid4().hex[:8].upper()}",
        "condition": "Cardiovascular Disease",
        "predicted_class": "Positive" if predicted else "Negative",
        "probability": round(probability, 4),
        "probability_available": True,
        "category": _category(probability),
        "model": "Logistic Regression Cardiovascular (real heart dataset)",
        "contributions": contributions,
        "important_parameters": payload.model_dump(),
        "clinical_context": "Blood pressure and cholesterol are only two inputs and do not independently classify cardiovascular disease.",
        "explanation": "The prediction combines age, chest pain type, resting measurements, ECG, exercise response, and other dataset-supported features.",
        "limitations": "This research model does not replace cardiovascular evaluation or diagnostic testing.",
        "disclaimer": DISCLAIMER,
    }
    ASSESSMENTS.insert(0, result)
    return result


@app.get("/assessments")
@app.get("/api/v1/assessments")
def assessments(limit: int = 100) -> dict:
    return {"assessments": ASSESSMENTS[:limit], "count": len(ASSESSMENTS)}


@app.get("/samples/{condition}")
@app.get("/api/v1/samples/{condition}")
def sample(condition: Literal["ckd", "diabetes", "cvd"]) -> dict:
    if condition == "ckd":
        ckd = _parse_ckd_arff(CKD_DIR / "chronic_kidney_disease_full.arff")
        ckd.rename(columns={
            "bp": "blood_pressure", "sg": "specific_gravity", "al": "albumin",
            "su": "sugar", "bgr": "blood_glucose", "bu": "blood_urea",
            "sc": "serum_creatinine", "hemo": "hemoglobin",
            "pcv": "packed_cell_volume", "rbcc": "red_blood_cell_count",
        }, inplace=True)
        names = ["age", "blood_pressure", "specific_gravity", "albumin", "sugar",
                 "blood_glucose", "blood_urea", "serum_creatinine", "hemoglobin",
                 "packed_cell_volume", "red_blood_cell_count"]
        selected = {}
        for label, expected in (("positive", "ckd"), ("negative", "notckd")):
            candidates = ckd[ckd["class"].astype(str).str.lower() == expected]
            for _, candidate in candidates.iterrows():
                numeric = {
                    name: float(pd.to_numeric(pd.Series([candidate[name]]), errors="coerce").iloc[0])
                    if pd.notna(candidate[name]) else np.nan
                    for name in names
                }
                if any(np.isnan(value) for value in numeric.values()):
                    continue
                frame = pd.DataFrame([[numeric[name] for name in names]], columns=names)
                predicted, _ = _positive_probability("ckd", frame)
                if (predicted == 1) == (expected == "ckd"):
                    selected[label] = numeric
                    break
        if len(selected) != 2:
            raise HTTPException(status_code=503, detail="Could not find matching positive and negative CKD records")
        return selected

    if condition == "diabetes":
        frame = pd.read_csv(SITE_DIR / "pima_preview.csv")
        names = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
                 "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"]
        selected = {}
        for label, outcome in (("positive", 1), ("negative", 0)):
            for _, row in frame[frame["Outcome"] == outcome].iterrows():
                input_frame = pd.DataFrame([[row[name] for name in names]], columns=names)
                predicted, _ = _positive_probability("diabetes", input_frame)
                if predicted == outcome:
                    selected[label] = {
                        "pregnancies": int(row["Pregnancies"]),
                        "glucose": float(row["Glucose"]),
                        "blood_pressure": float(row["BloodPressure"]),
                        "skin_thickness": float(row["SkinThickness"]),
                        "insulin": float(row["Insulin"]),
                        "bmi": float(row["BMI"]),
                        "diabetes_pedigree_function": float(row["DiabetesPedigreeFunction"]),
                        "age": int(row["Age"]),
                    }
                    break
        if len(selected) != 2:
            raise HTTPException(status_code=503, detail="Could not find matching positive and negative diabetes records")
        return selected

    frame = pd.read_csv(SITE_DIR / "heart_preview.csv")
    cp = {"TA": 3, "ATA": 2, "NAP": 1, "ASY": 0}
    ecg = {"Normal": 0, "ST": 1, "LVH": 2}
    slope = {"Up": 2, "Flat": 1, "Down": 0}
    inverse_cp = {value: key for key, value in cp.items()}
    inverse_ecg = {value: key for key, value in ecg.items()}
    inverse_slope = {value: key for key, value in slope.items()}

    def convert(row: pd.Series) -> dict:
        return {
            "age": int(row["age"]),
            "gender": "M" if int(row["sex"]) == 1 else "F",
            "chest_pain_type": inverse_cp[int(row["cp"])],
            "resting_bp": float(row["trestbps"]),
            "cholesterol": float(row["chol"]),
            "fasting_blood_sugar": int(row["fbs"]),
            "resting_ecg": inverse_ecg[int(row["restecg"])],
            "max_heart_rate": float(row["thalach"]),
            "exercise_angina": "Y" if int(row["exang"]) == 1 else "N",
            "st_depression": float(row["oldpeak"]),
            "st_slope": inverse_slope[int(row["slope"])],
        }

    selected = {}
    for label, target in (("positive", 1), ("negative", 0)):
        for _, row in frame[frame["target"] == target].iterrows():
            payload = convert(row)
            request = CVDRequest(**payload)
            input_frame = _cvd_frame(request)
            predicted, _ = _positive_probability("cvd", input_frame)
            if predicted == target:
                selected[label] = payload
                break
    if len(selected) != 2:
        raise HTTPException(status_code=503, detail="Could not find matching positive and negative cardiovascular records")
    return selected


@app.get("/")
def frontend_root() -> FileResponse:
    return FileResponse(SITE_DIR / "diagnova_dashboard" / "code.html")


app.mount("/", StaticFiles(directory=SITE_DIR, html=True), name="frontend")
