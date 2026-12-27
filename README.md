# Diagnova AI

Diagnova AI is an experimental multi-disease risk assessment web application for chronic kidney disease (CKD), diabetes, and cardiovascular disease.

The application uses real datasets and trained scikit-learn machine-learning pipelines to generate risk estimates and feature-level explanations. It is a research demonstration and is not a medical diagnosis.

![Diagnova AI](https://img.shields.io/badge/Diagnova-AI-1f4e79)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![Scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E)

## Features

- Separate prediction workflows for CKD, diabetes, and cardiovascular disease
- Real trained scikit-learn models saved as Joblib artifacts
- Medically recognized CKD and diabetes reference information
- Positive and negative predictions
- Model-estimated probability and risk category
- Local feature contribution explanations
- Real labelled dataset samples for testing
- Input validation and clear API error handling
- Model accuracy, precision, recall, F1, ROC-AUC, and confusion matrix metrics
- Permanent clinical and medical-disclaimer messaging

## Project Structure

```text
Diagnova-AI/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── test_api.py
│   └── models/
│       ├── ckd.joblib
│       ├── cvd.joblib
│       ├── diabetes.joblib
│       └── model and feature metadata
└── Diagnova-AI/
    ├── disease_assessment_forms/
    ├── prediction_results/
    ├── model_performance/
    ├── assessment_history/
    ├── diagnova_dashboard/
    ├── about_project/
    ├── ckd_data/
    ├── pima_preview.csv
    └── heart_preview.csv
```

## Technologies

- Python 3.10+
- FastAPI
- Pydantic
- Pandas
- NumPy
- Scikit-learn
- Joblib
- Uvicorn
- HTML, CSS, and JavaScript

## Datasets

### CKD

The CKD model uses the Chronic Kidney Disease ARFF dataset included in:

```text
Diagnova-AI/ckd_data/Chronic_Kidney_Disease/
chronic_kidney_disease_full.arff
```

The pipeline uses the 11 CKD features exposed by the assessment form.

### Diabetes

The diabetes model uses the Pima/preview dataset in:

```text
Diagnova-AI/pima_preview.csv
```

### Cardiovascular Disease

The cardiovascular model uses the heart-disease preview dataset in:

```text
Diagnova-AI/heart_preview.csv
```

## Installation

Clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd <repository-directory>
cd Diagnova-AI
```

Create and activate a virtual environment.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
pip install -r backend\requirements.txt
```

## Running the Application

Open two terminals.

### Terminal 1: Start the API

```powershell
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

API documentation:

```text
http://127.0.0.1:8001/docs
```

Health endpoint:

```text
http://127.0.0.1:8001/health
```

### Terminal 2: Start the frontend

```powershell
cd Diagnova-AI
python -m http.server 5500
```

Open the assessment page:

```text
http://127.0.0.1:5500/disease_assessment_forms/code.html
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | API and model availability |
| GET | `/models/metrics` | Metrics for all trained models |
| GET | `/models/metrics/{condition}` | Metrics for CKD, diabetes, or CVD |
| GET | `/samples/{condition}` | Positive and negative real labelled samples |
| POST | `/predict/ckd` | Chronic kidney disease prediction |
| POST | `/predict/diabetes` | Diabetes prediction |
| POST | `/predict/cardiovascular` | Cardiovascular disease prediction |

The original `/api/v1` routes are also retained for compatibility.

## Using the Website

1. Open the Disease Assessment Forms page.
2. Select CKD, Diabetes, or Cardiovascular Disease.
3. Enter all required values.
4. Use **Load Sample Data** to populate a real labelled dataset record.
5. Click the disease-specific prediction button.
6. Review the predicted class, probability, risk category, important parameters, and feature contributions.

## Example API Requests

### CKD

```json
{
  "age": 48,
  "blood_pressure": 70,
  "specific_gravity": 1.005,
  "albumin": 4,
  "sugar": 0,
  "blood_glucose": 117,
  "blood_urea": 56,
  "serum_creatinine": 3.8,
  "hemoglobin": 11.2,
  "packed_cell_volume": 32,
  "red_blood_cell_count": 3.9
}
```

### Diabetes

```json
{
  "pregnancies": 6,
  "glucose": 148,
  "blood_pressure": 72,
  "skin_thickness": 35,
  "insulin": 0,
  "bmi": 33.6,
  "diabetes_pedigree_function": 0.627,
  "age": 50
}
```

### Cardiovascular Disease

```json
{
  "age": 63,
  "gender": "M",
  "chest_pain_type": "TA",
  "resting_bp": 145,
  "cholesterol": 233,
  "fasting_blood_sugar": 1,
  "resting_ecg": "Normal",
  "max_heart_rate": 150,
  "exercise_angina": "N",
  "st_depression": 2.3,
  "st_slope": "Down"
}
```

## Testing

The backend test script verifies real positive and negative dataset samples across all three endpoints and checks missing or invalid values.

```powershell
cd backend
python test_api.py
```

Expected result:

```text
Diagnova AI endpoint tests passed
```

## Clinical Reference Information

### CKD

CKD eGFR categories:

- G1: at least 90
- G2: 60-89
- G3a: 45-59
- G3b: 30-44
- G4: 15-29
- G5: below 15

Urine ACR categories:

- A1: below 30 mg/g
- A2: 30-300 mg/g
- A3: above 300 mg/g

CKD requires persistent abnormalities for at least three months or other evidence of kidney damage. eGFR alone does not establish CKD.

### Diabetes

- HbA1c below 5.7%: normal
- HbA1c 5.7-6.4%: prediabetes
- HbA1c at least 6.5%: diabetes
- Fasting glucose below 100 mg/dL: normal
- Fasting glucose 100-125 mg/dL: prediabetes
- Fasting glucose at least 126 mg/dL: diabetes

These are clinical reference ranges, separate from the machine-learning prediction.

### Cardiovascular Disease

Blood pressure or cholesterol by itself does not classify cardiovascular disease. The cardiovascular model combines multiple dataset-supported clinical features.

## Model Explainability

For each prediction, the API returns feature-level signed contributions calculated from the trained logistic regression pipeline. Positive contributions increase the model's estimated positive-class score, while negative contributions decrease it.

The feature contributions are linear pipeline attributions and should not be interpreted as causal effects.

## Disclaimer

> This platform is an experimental AI research demonstration. It does not provide a medical diagnosis. Predictions must not replace professional medical advice.

Do not use this application for emergency decisions or diagnosis. Consult a qualified healthcare professional for medical concerns.

## Deploying to Vercel

The repository includes `vercel.json`, a root `requirements.txt`, and the `api/index.py` serverless entry point. Import the GitHub repository in Vercel and deploy it from the repository root.

The frontend is served as static files, and API requests to `/api/v1/*` are routed to the FastAPI application. No separate backend host or localhost URL is required.

## License

Add a license file before publishing the project publicly if you intend to distribute or reuse the code.
