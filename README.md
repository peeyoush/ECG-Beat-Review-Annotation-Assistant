# ECG Beat Review & Annotation Assistant

A web-based ECG beat classification, visualization, review, and annotation platform powered by machine learning. The application allows users to upload ECG recordings, analyze heartbeat patterns, inspect individual beats, review model predictions, make manual annotations, and export results.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Screenshots](#screenshots)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [ECG Beat Classification](#ecg-beat-classification)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [API Overview](#api-overview)
- [Data Export](#data-export)
- [Future Enhancements](#future-enhancements)
- [License](#license)
- [Author](#author)

---

## Overview

The ECG Beat Review & Annotation Assistant is designed to simplify the process of working with ECG recordings and their beat-level classifications.

It combines a machine learning pipeline with an interactive web interface to provide a complete workflow for ECG analysis and annotation.

Users can upload ECG recordings, inspect classification results, visualize ECG waveforms, examine individual heartbeat predictions, apply manual corrections, and export reviewed annotations.

The system consists of three main components:

- **Frontend:** An interactive React application for ECG visualization, classification results, and annotation workflows.
- **Backend:** A FastAPI application responsible for data ingestion, signal processing, machine learning inference, annotation management, and API communication.
- **Database:** PostgreSQL for persistent storage of recording information, beat predictions, and review data.

---

## Features

### ECG Recording Management
- Upload ECG recordings for processing.
- Enter recording-related information.
- Search for existing recordings using their Record ID.
- Retrieve recording details and associated beat information.

### Machine Learning Classification
- Process ECG signals through the trained machine learning pipeline.
- Generate beat-level classification predictions.
- Display classification summaries and class distributions.
- Retrieve model information and metadata.

### ECG Signal Visualization
- Interactive ECG waveform visualization using Plotly.
- Inspect individual regions of an ECG recording.
- Navigate through different signal time windows.
- Examine heartbeat positions and classification information.

### Beat Review and Annotation
- Inspect individual heartbeat records.
- Review predicted beat classifications.
- Apply manual corrections to beat labels.
- Maintain separate model predictions and final reviewed annotations.
- Filter beats based on classification and review information.

### Results and Statistics
- View recording summaries.
- Explore beat classification distributions.
- Inspect beat-level information and timeline data.
- Review classification results.

### Export Functionality
- Export recording results in CSV format.
- Export structured results in JSON format.
- Download reviewed annotations for further analysis.

---

## Screenshots

Add screenshots of the application to the `docs/images/` directory and update the image paths below.

### Home Page

![Home Page](docs/images/home.png)

### ECG Recording Upload

![ECG Upload Page](docs/images/classification.png)

### Classification Results

![Classification Results](docs/images/results.png)

### ECG Waveform Visualization

![ECG Waveform](docs/images/ecg-waveform.png)

### Beat Review and Annotation

![Beat Review](docs/images/beat-review.png)

### Export Results

![Export Results](docs/images/export.png)

---

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Build Tool | Vite |
| Frontend Language | JavaScript (ES6+) |
| Styling | CSS |
| Routing | React Router |
| ECG Visualization | Plotly |
| Backend | FastAPI |
| Backend Language | Python |
| Data Validation | Pydantic |
| Database | PostgreSQL |
| Machine Learning | Python-based ML Pipeline |
| API Communication | REST API |
| Version Control | Git and GitHub |

---

## System Architecture

The application follows a modular frontend-backend architecture.

```text
                    ┌─────────────────────────┐
                    │       React UI          │
                    │                         │
                    │  Upload / Visualization │
                    │  Classification / Review│
                    │  Annotation / Export    │
                    └────────────┬────────────┘
                                 │
                                 │ REST API
                                 │
                    ┌────────────▼────────────┐
                    │       FastAPI           │
                    │                         │
                    │      API Routes         │
                    │      Services           │
                    │      Signal Processing  │
                    │      ML Inference       │
                    │      Annotation Logic   │
                    └────────────┬────────────┘
                                 │
                     ┌───────────┴───────────┐
                     │                       │
          ┌──────────▼──────────┐  ┌─────────▼──────────┐
          │    ML Pipeline      │  │    PostgreSQL      │
          │                     │  │                    │
          │ Signal Features     │  │ Recording Data     │
          │ Beat Classification │  │ Beat Information   │
          │ Model Predictions   │  │ Review Information │
          └─────────────────────┘  └────────────────────┘
```

### Application Flow

1. The user uploads an ECG recording through the frontend.
2. The frontend sends the recording and associated information to the backend.
3. FastAPI handles the incoming request and passes the data to the relevant processing services.
4. The backend processes the ECG signal and executes the machine learning pipeline.
5. Beat-level predictions and associated recording information are made available through the API.
6. The frontend retrieves the results and displays the waveform, classification summaries, and individual beats.
7. Users can review predictions and submit manual annotation corrections.
8. The reviewed information can be exported in CSV or JSON format.

---

## Project Structure

The repository is organized into separate frontend, backend, documentation, and shared contract directories.

```text
ecg-annotator/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │
│   │   ├── core/
│   │   ├── io/
│   │   ├── ml/
│   │   ├── model_artifacts/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── storage/
│   │
│   ├── scripts/
│   ├── tests/
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── Dockerfile
│   └── README.md
│
├── contracts/
│   ├── class_catalog.json
│   ├── export_symbol_map.json
│   └── openapi.json
│
├── docs/
│   ├── architecture.md
│   ├── decisions.md
│   ├── privacy.md
│   └── security-and-privacy.md
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── classification/
│   │   │   ├── export/
│   │   │   ├── home/
│   │   │   ├── layout/
│   │   │   ├── recordings/
│   │   │   ├── results/
│   │   │   └── review/
│   │   │
│   │   ├── constants/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── services/
│   │   └── styles/
│   │
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

### Directory Responsibilities

| Directory | Responsibility |
|---|---|
| `backend/app/api` | API routes and request handling |
| `backend/app/core` | Application configuration and core utilities |
| `backend/app/io` | ECG input parsing, validation, and signal preparation |
| `backend/app/ml` | Machine learning pipeline and feature processing |
| `backend/app/model_artifacts` | Trained model and model metadata |
| `backend/app/schemas` | Pydantic request and response schemas |
| `backend/app/services` | Application business logic |
| `backend/app/storage` | Database and repository implementations |
| `backend/scripts` | Database and development utility scripts |
| `backend/tests` | Backend unit and API tests |
| `contracts` | Shared API and classification definitions |
| `docs` | Architecture and project documentation |
| `frontend/src/components` | Reusable UI components |
| `frontend/src/pages` | Application pages |
| `frontend/src/routes` | Frontend routing configuration |
| `frontend/src/services` | Backend API communication |
| `frontend/src/hooks` | Reusable React hooks |
| `frontend/src/styles` | Global and responsive styles |

---

## How It Works

### 1. Recording Upload

The user selects an ECG recording and provides the required recording information through the upload interface.

The backend receives the recording, validates the input, and processes the signal.

### 2. Signal Processing

The backend handles ECG input parsing, validation, and signal preparation before passing the required data to the machine learning pipeline.

### 3. Beat Classification

The trained machine learning pipeline processes the ECG signal and generates beat-level classification predictions.

### 4. Results Visualization

The frontend retrieves the classification results and displays:

- ECG waveform.
- Beat-level predictions.
- Classification distribution.
- Recording summary.
- Beat timeline.

### 5. Manual Review

The user can select individual beats, inspect their information, and correct the predicted classification.

The application maintains the model-generated label separately from the final reviewed label.

### 6. Results Export

The user can download the recording's classification and annotation information in CSV or JSON format.

---

## ECG Beat Classification

The application uses five beat categories:

| Label | Category |
|---|---|
| N | Normal beat |
| S | Supraventricular ectopic beat |
| V | Ventricular ectopic beat |
| F | Fusion beat |
| Q | Unknown beat |

These categories follow the AAMI beat-class grouping used by the project.

---

## Installation and Setup

### Prerequisites

Make sure the following tools are installed:

- Python
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the Repository

```cmd
git clone https://github.com/peeyoush/ECG-Beat-Review-Annotation-Assistant.git
```

Navigate into the project:

```cmd
cd ECG-Beat-Review-Annotation-Assistant
```

### 2. Backend Setup

Navigate to the backend directory:

```cmd
cd backend
```

Create a Python virtual environment:

```cmd
python -m venv .venv
```

Activate the environment:

```cmd
.venv\Scripts\activate
```

Install backend dependencies:

```cmd
pip install -r requirements.txt
```

Create the environment file:

```cmd
copy .env.example .env
```

Open the `.env` file and configure the required application settings, including the PostgreSQL connection details.

### 3. PostgreSQL Setup

Make sure your PostgreSQL server is running.

Create a PostgreSQL database for the application.

Configure the database connection settings in:

```text
backend/.env
```

Initialize the database using the project's database initialization script:

```cmd
python -m scripts.init_db
```

### 4. Frontend Setup

Open another CMD window and navigate to the project root.

Enter the frontend directory:

```cmd
cd frontend
```

Install frontend dependencies:

```cmd
npm install
```

Create the frontend environment file:

```cmd
copy .env.example .env
```

Configure the backend API URL according to the frontend environment example.

---

## Running the Application

The backend and frontend are started separately.

### Start the Backend

From the `backend` directory, with the virtual environment activated:

```cmd
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

### Start the Frontend

From the `frontend` directory:

```cmd
npm run dev
```

By default, the Vite development server runs at:

```text
http://localhost:5173
```

Open the URL displayed in your terminal to access the application.

### Build the Frontend

To generate a production build:

```cmd
npm run build
```

The generated production files are placed in the frontend build output directory.

---

## API Overview

The backend exposes REST API endpoints for recording management, signal retrieval, beat information, annotation updates, and data export.

Base API prefix:

```text
/api/v1
```

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Check backend health |
| GET | `/api/v1/records/{record_id}` | Retrieve recording information |
| GET | `/api/v1/records/{record_id}/signal` | Retrieve ECG signal data |
| GET | `/api/v1/records/{record_id}/beats` | Retrieve beat information |
| GET | `/api/v1/records/{record_id}/timeline` | Retrieve recording timeline |
| PATCH | `/api/v1/records/{record_id}/beats/{beat_id}` | Update beat annotation |
| GET | `/api/v1/records/{record_id}/export?format=csv` | Export results as CSV |
| GET | `/api/v1/records/{record_id}/export?format=json` | Export results as JSON |

For additional API details, use the interactive Swagger documentation at `/docs` while the backend is running.

---

## Data Export

The application supports two export formats.

### CSV

Provides tabular data suitable for spreadsheet applications and further analysis.

### JSON

Provides structured recording, classification, and annotation information for programmatic use.

---

## Future Enhancements

Potential areas for further development include:

- Expanded ECG recording management.
- Additional waveform navigation and analysis tools.
- Enhanced annotation and review workflows.
- Additional export formats.
- Detailed recording analytics.
- Improved testing and deployment automation.

---

## License

Add the project's chosen license here and include the corresponding `LICENSE` file in the repository.

---

## Author

**Peeyoush Shah**

- GitHub: [@peeyoush](https://github.com/peeyoush)
- Project Repository: [ECG Beat Review & Annotation Assistant](https://github.com/peeyoush/ECG-Beat-Review-Annotation-Assistant)
