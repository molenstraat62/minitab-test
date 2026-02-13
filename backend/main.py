from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
import numpy as np
import io
import os
import logic

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    data: List[float]
    enabled_rules: Optional[List[int]] = None

@app.post("/api/analyze")
async def analyze_data(request: AnalyzeRequest):
    data = request.data
    enabled_rules = request.enabled_rules

    if not data or len(data) < 2:
        raise HTTPException(status_code=400, detail="Insufficient data. Need at least 2 points.")

    stats = logic.calculate_imr_stats(data)
    if not stats:
        raise HTTPException(status_code=400, detail="Could not calculate stats.")

    violations = logic.check_nelson_rules(data, stats["mean"], stats["sigma"], enabled_rules)

    return {
        "stats": stats,
        "violations": violations
    }

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
         raise HTTPException(status_code=400, detail="Invalid file type. Please upload Excel or CSV.")

    contents = await file.read()

    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))

        # Try to find a numeric column
        numeric_cols = df.select_dtypes(include=['number']).columns

        if len(numeric_cols) == 0:
             raise HTTPException(status_code=400, detail="No numeric data found in file.")

        # Just take the first numeric column for now
        target_col = numeric_cols[0]
        data = df[target_col].dropna().tolist()

        return {
            "filename": file.filename,
            "column": target_col,
            "data": data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

# Serve frontend static files if they exist
frontend_dist = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "dist")

if os.path.exists(frontend_dist):
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
