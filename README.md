# 📚 End-to-End Books Recommender System

A production-ready, collaborative-filtering book recommender built on the **Book-Crossing dataset** using **K-Nearest Neighbours**. The project covers the full ML lifecycle — data ingestion, validation, transformation, model training — and surfaces recommendations through a **Streamlit** web application. It is containerised with **Docker** for one-command deployment.

---

## Table of Contents

- [Demo](#demo)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [Quick Start](#quick-start)
- [Running the Training Pipeline](#running-the-training-pipeline)
- [Launching the Web App](#launching-the-web-app)
- [Docker Deployment](#docker-deployment)
- [Configuration](#configuration)
- [Tech Stack](#tech-stack)

---

## Demo

| Select a book | Get top-5 recommendations with cover art |
|---|---|
| Dropdown of all eligible titles | 5-column grid with poster images fetched live |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  User Interface Layer                    │
│           Streamlit Web Application  (app.py)            │
│  Book Selector · Train Button · Recommendation Grid     │
└────────────────────────┬────────────────────────────────┘
                         │
         ┌───────────────▼───────────────┐
         │      ML Training Pipeline     │
         │                               │
         │  Stage 0: Data Ingestion      │  Download ZIP → extract CSVs
         │  Stage 1: Data Validation     │  Filter users/books → clean_data.csv
         │  Stage 2: Data Transformation │  Pivot table → .pkl artifacts
         │  Stage 3: Model Trainer       │  KNN on sparse CSR matrix
         └───────────────┬───────────────┘
                         │
         ┌───────────────▼───────────────┐
         │      Recommendation Engine    │
         │  Load model.pkl               │
         │  KNN predict (k=6 neighbours) │
         │  Fetch cover posters via URL  │
         │  Return top-5 titles          │
         └───────────────────────────────┘
```

---

## Project Structure

```
Book_Recommend/
│
├── app.py                          # Streamlit web application
├── train_pipeline.py               # CLI: run all 4 pipeline stages
├── config.yaml                     # Centralised config (paths, hyperparams)
├── requirements.txt
├── setup.py
├── Dockerfile
│
├── src/
│   └── book_recommender/
│       ├── __init__.py
│       ├── logger.py               # Rotating file + stdout logger
│       ├── exception.py            # BookRecommenderException (file + line)
│       ├── utils.py                # read_yaml, save_object, load_object
│       ├── configuration.py        # AppConfiguration — parses config.yaml
│       │
│       ├── entity/
│       │   └── config_entity.py    # 5 namedtuple config entities
│       │
│       ├── components/
│       │   ├── data_ingestion.py       # Stage 0
│       │   ├── data_validation.py      # Stage 1
│       │   ├── data_transformation.py  # Stage 2
│       │   ├── model_trainer.py        # Stage 3
│       │   └── model_recommendation.py # Inference engine
│       │
│       └── pipeline/
│           ├── stage_00_data_ingestion.py
│           ├── stage_01_data_validation.py
│           ├── stage_02_data_transformation.py
│           └── stage_03_model_trainer.py
│
├── artifacts/                      # Auto-created at runtime
│   ├── dataset/
│   │   ├── raw_data/               # Downloaded ZIP
│   │   ├── ingested_data/          # Extracted CSVs
│   │   ├── clean_data/             # Filtered & merged CSV
│   │   └── transformed_data/
│   ├── serialized_objects/
│   │   ├── book_pivot.pkl          # Title × User-ID pivot table
│   │   ├── book_names.pkl          # List of eligible book titles
│   │   └── final_rating.pkl        # Book metadata + cover URLs
│   └── trained_model/
│       └── model.pkl               # Trained KNN model
│
└── logs/                           # Auto-created timestamped log files
```

---

## How It Works

### Stage 0 — Data Ingestion
Downloads the Book-Crossing dataset ZIP from the configured URL and extracts it to `artifacts/dataset/ingested_data/`.

### Stage 1 — Data Validation
Loads `BX-Books.csv` and `BX-Book-Ratings.csv`, applies two quality filters:
- **Users** must have rated ≥ 200 books
- **Books** must have received ≥ 50 ratings

The filtered data is merged and saved as `clean_data.csv`.

### Stage 2 — Data Transformation
Builds a **Book-Title × User-ID pivot table** from clean data, fills missing values with 0, and serialises three artefacts:
- `book_pivot.pkl` — the pivot matrix
- `book_names.pkl` — list of all eligible titles (used to populate the UI dropdown)
- `final_rating.pkl` — deduplicated book metadata including cover image URLs

### Stage 3 — Model Training
Converts the pivot table to a **scipy sparse CSR matrix** and fits a `sklearn.neighbors.NearestNeighbors` model:

| Parameter | Value |
|---|---|
| n_neighbors | 6 |
| algorithm | brute |
| metric | cosine |

The trained model is saved to `artifacts/trained_model/model.pkl`.

### Recommendation Engine
Given a book title, the engine:
1. Looks up the book's row vector in the pivot table
2. Queries the KNN model for the 6 closest neighbours (index 0 = query book itself, skipped)
3. Fetches cover images from stored URLs via HTTP
4. Returns the top-5 titles and their `PIL.Image` objects to the UI

---

## Quick Start

### Prerequisites
- Python 3.7+
- Internet access (for dataset download and poster fetching)

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd Book_Recommend
```

### 2. Install dependencies

```bash
python -m pip install -e .
python -m pip install -r requirements.txt
```

---

## Running the Training Pipeline

### Option A — CLI (all 4 stages at once)

```bash
python train_pipeline.py
```

### Option B — Run individual stages

```bash
python -m src.book_recommender.pipeline.stage_00_data_ingestion
python -m src.book_recommender.pipeline.stage_01_data_validation
python -m src.book_recommender.pipeline.stage_02_data_transformation
python -m src.book_recommender.pipeline.stage_03_model_trainer
```

Training logs are written to `logs/<timestamp>.log` and streamed to stdout.

---

## Launching the Web App

```bash
python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

**First-time use:**
1. Click **Train Model** in the left sidebar — this runs all 4 pipeline stages automatically.
2. Once training completes, select a book from the dropdown.
3. Click **Show Recommendations** to see the top-5 similar books with cover art.

---

## Docker Deployment

### Build the image

```bash
docker build -t book-recommender .
```

### Run the container

```bash
docker run -p 8501:8501 book-recommender
```

Open [http://localhost:8501](http://localhost:8501). The app runs on `python:3.7-slim-buster` with Streamlit serving on port 8501.

---

## Configuration

All paths and hyperparameters live in [`config.yaml`](config.yaml). Edit this file to change anything without touching source code.

| Key | Description | Default |
|---|---|---|
| `data_ingestion.source_url` | URL of the dataset ZIP | GitHub-hosted BX-Books |
| `data_validation.min_user_ratings` | Min ratings per user to be included | `200` |
| `data_validation.min_book_ratings` | Min ratings per book to be included | `50` |
| `model_trainer.n_neighbors` | KNN neighbours to fit | `6` |
| `model_trainer.algorithm` | KNN algorithm | `brute` |
| `model_trainer.metric` | Distance metric | `cosine` |
| `model_recommendation.n_recommendations` | Books returned per query | `5` |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.7+ |
| ML / Maths | scikit-learn, scipy, numpy |
| Data | pandas |
| UI | Streamlit |
| Image handling | Pillow, requests |
| Config | PyYAML |
| Containerisation | Docker (python:3.7-slim-buster) |
| Logging | Python `logging` (file + stdout) |
