from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import torch
from chronos import ChronosPipeline # Amazon Chronos package

app = FastAPI(title="Amazon Chronos Forecasting Service")

# Load model locally; requires downloading the model weights.
pipeline = ChronosPipeline.from_pretrained(
    "amazon/chronos-t5-small",
    device_map="auto", # will use GPU if available
    torch_dtype=torch.bfloat16,
)

class ForecastRequest(BaseModel):
    context_data: List[float]
    prediction_length: int = 12

@app.post("/forecast")
def generate_forecast(request: ForecastRequest):
    if not request.context_data:
        raise HTTPException(status_code=400, detail="Context data cannot be empty.")
    
    # Chronos expects a tensor for context
    context = torch.tensor(request.context_data)
    
    try:
        # Generate prediction
        forecast = pipeline.predict(
            context,
            request.prediction_length,
            num_samples=20,
            temperature=1.0,
            top_k=50,
            top_p=1.0
        )
        
        # Get median/quantiles
        low, median, high = torch.quantile(forecast[0], torch.tensor([0.1, 0.5, 0.9]), dim=0)
        
        return {
            "forecast_median": median.tolist(),
            "forecast_low_10": low.tolist(),
            "forecast_high_90": high.tolist()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
