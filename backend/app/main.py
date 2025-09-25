"""FastAPI application exposing commission management endpoints."""
from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .datastore import DataStore
from .schemas import (
    Agent,
    AgentCreate,
    SummaryReport,
    Transaction,
    TransactionCreate,
)

DATA_FILE = Path(__file__).resolve().parent / "data.json"

def get_datastore() -> DataStore:
    return DataStore(DATA_FILE)


app = FastAPI(title="Real Estate Commission Service", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/agents", response_model=List[Agent])
def list_agents(store: DataStore = Depends(get_datastore)) -> List[Agent]:
    """Return all registered agents."""
    return store.list_agents()


@app.post("/agents", response_model=Agent, status_code=201)
def create_agent(
    payload: AgentCreate, store: DataStore = Depends(get_datastore)
) -> Agent:
    """Add a new agent to the system."""
    return store.add_agent(payload)


@app.get("/transactions", response_model=List[Transaction])
def list_transactions(store: DataStore = Depends(get_datastore)) -> List[Transaction]:
    """Return previously logged transactions."""
    return store.list_transactions()


@app.post("/transactions", response_model=Transaction, status_code=201)
def create_transaction(
    payload: TransactionCreate, store: DataStore = Depends(get_datastore)
) -> Transaction:
    agent = store.get_agent(payload.agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    return store.add_transaction(payload, agent)


@app.get("/reports/summary", response_model=SummaryReport)
def summary_report(store: DataStore = Depends(get_datastore)) -> SummaryReport:
    rows, total_sales, total_commission = store.build_summary()
    return SummaryReport(
        generated_on=date.today(),
        totals=rows,
        grand_total_sales=total_sales,
        grand_total_commission=total_commission,
    )
