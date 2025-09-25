"""Simple JSON backed datastore for the commission tracker."""
from __future__ import annotations

import json
from pathlib import Path
from threading import Lock
from typing import Dict, List, Tuple

from . import schemas


class DataStore:
    """Persists data to a JSON file and provides helper operations."""

    def __init__(self, file_path: Path):
        self._file_path = file_path
        self._lock = Lock()
        if not self._file_path.exists():
            self._write({"agents": [], "transactions": []})

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _read(self) -> Dict[str, List[dict]]:
        with self._lock:
            raw = self._file_path.read_text() or "{}"
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                data = {}
            data.setdefault("agents", [])
            data.setdefault("transactions", [])
            return data

    def _write(self, data: Dict[str, List[dict]]) -> None:
        with self._lock:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            self._file_path.write_text(json.dumps(data, indent=2, sort_keys=True))

    def _next_id(self, items: List[dict]) -> int:
        if not items:
            return 1
        return max(item["id"] for item in items) + 1

    # ------------------------------------------------------------------
    # Agents
    # ------------------------------------------------------------------
    def list_agents(self) -> List[schemas.Agent]:
        data = self._read()
        return [schemas.Agent(**row) for row in data["agents"]]

    def get_agent(self, agent_id: int) -> schemas.Agent | None:
        for agent in self.list_agents():
            if agent.id == agent_id:
                return agent
        return None

    def add_agent(self, payload: schemas.AgentCreate) -> schemas.Agent:
        data = self._read()
        agent_dict = payload.dict()
        agent_dict["id"] = self._next_id(data["agents"])
        data["agents"].append(agent_dict)
        self._write(data)
        return schemas.Agent(**agent_dict)

    # ------------------------------------------------------------------
    # Transactions
    # ------------------------------------------------------------------
    def list_transactions(self) -> List[schemas.Transaction]:
        data = self._read()
        return [schemas.Transaction(**row) for row in data["transactions"]]

    def add_transaction(
        self, payload: schemas.TransactionCreate, agent: schemas.Agent
    ) -> schemas.Transaction:
        data = self._read()
        tx_dict = payload.dict()
        tx_dict["id"] = self._next_id(data["transactions"])
        tx_dict["commission_amount"] = self._calculate_commission(tx_dict, agent)
        tx_dict["agent_name"] = agent.name
        data["transactions"].append(tx_dict)
        self._write(data)
        return schemas.Transaction(**tx_dict)

    def _calculate_commission(
        self, tx: Dict[str, object], agent: schemas.Agent
    ) -> float:
        rate = tx.get("commission_rate") or agent.commission_rate
        amount = float(tx["sale_price"]) * (float(rate) / 100.0)
        return round(amount, 2)

    # ------------------------------------------------------------------
    # Reporting
    # ------------------------------------------------------------------
    def build_summary(self) -> Tuple[List[schemas.SummaryRow], float, float]:
        agents = {agent.id: agent for agent in self.list_agents()}
        summary: Dict[int, schemas.SummaryRow] = {}
        grand_sales = 0.0
        grand_commission = 0.0
        for tx in self.list_transactions():
            agent = agents.get(tx.agent_id)
            if agent is None:
                # Should not happen, but continue gracefully
                continue
            row = summary.setdefault(
                agent.id,
                schemas.SummaryRow(
                    agent_id=agent.id,
                    agent_name=agent.name,
                    brokerage=agent.brokerage,
                ),
            )
            row.transaction_count += 1
            row.total_sales = round(row.total_sales + tx.sale_price, 2)
            row.total_commission = round(row.total_commission + tx.commission_amount, 2)
            grand_sales += tx.sale_price
            grand_commission += tx.commission_amount
        return list(summary.values()), round(grand_sales, 2), round(grand_commission, 2)
