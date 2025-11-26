from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any

from .services import run_traditional_vs_roth, run_wsj_baseline

app = FastAPI(
    title="Roth Conversion Strategy Simulator",
    description="Compare Traditional vs Roth IRA strategies using Monte Carlo simulation.",
    version="0.1.0",
)

# ---------- CORS (allow frontend on localhost:5173) ----------

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Request Models ----------

class TraditionalVsRothRequest(BaseModel):
    current_age: int = Field(55, ge=0, le=100)
    retirement_age: int = Field(65, ge=0, le=100)
    initial_balance: float = Field(1_000_000.0, ge=0)
    horizon_years: int = Field(20, ge=1, le=60)
    annual_spending: float = Field(0.0, ge=0)
    filing_status: str = Field("single", pattern="^(single|married)$")
    n_paths: int = Field(50_000, ge=1000, le=500_000)
    mean_return: float = Field(0.06)
    volatility: float = Field(0.15)


class WsjBaselineRequest(BaseModel):
    initial_balance: float = Field(1_000_000.0, ge=0)
    horizon_years: int = Field(10, ge=1, le=60)
    flat_rate_percent: float = Field(30.0, ge=0.0, le=70.0)
    n_paths: int = Field(50_000, ge=1000, le=500_000)
    mean_return: float = Field(0.06)
    volatility: float = Field(0.15)


# ---------- Response Model (loosely typed) ----------

class SimulationResponse(BaseModel):
    summary: List[Dict[str, Any]]
    win_probabilities: Dict[str, float]


# ---------- Endpoints ----------

@app.post("/simulate/traditional-vs-roth", response_model=SimulationResponse)
def simulate_traditional_vs_roth_endpoint(payload: TraditionalVsRothRequest):
    result = run_traditional_vs_roth(
        current_age=payload.current_age,
        retirement_age=payload.retirement_age,
        initial_balance=payload.initial_balance,
        horizon_years=payload.horizon_years,
        annual_spending=payload.annual_spending,
        filing_status=payload.filing_status,
        n_paths=payload.n_paths,
        mean_return=payload.mean_return,
        volatility=payload.volatility,
    )
    return result


@app.post("/simulate/wsj-baseline", response_model=SimulationResponse)
def simulate_wsj_baseline_endpoint(payload: WsjBaselineRequest):
    result = run_wsj_baseline(
        initial_balance=payload.initial_balance,
        horizon_years=payload.horizon_years,
        flat_rate=payload.flat_rate_percent / 100.0,
        n_paths=payload.n_paths,
        mean_return=payload.mean_return,
        volatility=payload.volatility,
    )
    return result
