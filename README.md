# I-MR Chart Application

A full-stack application for I-MR (Individual-Moving Range) control charts with all 8 Nelson rules.

## Features

-   **I-MR Charts**: Interactive Plotly charts for Individual and Moving Range.
-   **Nelson Rules**: All 8 rules implemented and configurable.
-   **Data Input**: Manual entry or Excel/CSV upload.
-   **Multi-language**: English and Dutch support.
-   **Technology**: Python (FastAPI) backend, React (Vite) frontend.

## Installation

1.  **Backend Setup**:
    ```bash
    cd backend
    pip install -r requirements.txt
    ```

2.  **Frontend Setup**:
    ```bash
    cd frontend
    npm install
    npm run build
    ```

## Running the Application

To run the full application (backend serving frontend):

```bash
cd backend
python main.py
```

Access the application at `http://localhost:8000`.

## Development

-   **Backend**: `cd backend && uvicorn main:app --reload`
-   **Frontend**: `cd frontend && npm run dev`
