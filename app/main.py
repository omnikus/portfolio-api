"""
It's a tiny transfers from my work project, without sensitive data

The business logic is reduced for example

"""

import os
import uuid
from datetime import UTC, datetime
from decimal import Decimal

from fastapi import FastAPI, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from pydantic import BaseModel, Field

APP_VERSION = os.getenv("APP_VERSION", "dev")

app = FastAPI(title="ledger-example", version=APP_VERSION)

TRANSFERS = Counter("ledger_transfers_total", "Transfers processed", ["status"])

_balances = {}
_transfers = {}

class AccountIn(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    balance: Decimal = Field(default=Decimal(0), ge=0)


class TransferIn(BaseModel):
    source: str
    destination: str
    amount: Decimal = Field(gt=0)


def reset_state() -> None:
    _balances.clear()
    _transfers.clear()


@app.get("/health")
def healthcheck() -> dict:
    return{"status": "UP", "version": APP_VERSION}


@app.get("/ready")
def ready() -> dict:
    return{"status": "ready"}


@app.post("/accounts", status_code=201)
def create_account(account: AccountIn) -> dict:
    if account.id in _balances:
        raise HTTPException(status_code=409, detail="account already exists")
    _balances[account.id] = account.balance
    return{"id": account.id, "balance": str(account.balance)}

@app.get("/accounts/{account_id}")
def get_account(account_id: str) -> dict:
    if account_id not in _balances:
        raise HTTPException(status_code=404, detail="account not found")
    return {"id": account_id, "balance": str(_balances[account_id])}


@app.post("/transfers", status_code=201)
def create_transfer(transfer: TransferIn) -> dict:
    if transfer.source == transfer.destination:
        TRANSFERS.labels(status="rejected").inc()
        raise HTTPException(status_code=422, detail="source and desctianton must differ")
    for account_id in (transfer.source, transfer.destination):
        if account_id not in _balances:
            TRANSFERS.labels(status="rejected").inc()
            raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    if _balances[transfer.source] < transfer.amount:
        TRANSFERS.labels(status="rejected").inc()
        raise HTTPException(status_code=409, detail="insufficient funds")
    
    _balances[transfer.source] -= transfer.amount
    _balances[transfer.destination] += transfer.amount
    transfer_id = str(uuid.uuid4())

    record = {
        "id": transfer_id,
        "source": transfer.source,
        "destination": transfer.destination,
        "amount": str(transfer.amount),
        "created_at": datetime.now(UTC).isoformat(),
    }

    _transfers[transfer_id] = record
    TRANSFERS.labels(status="succeded").inc()
    return record


@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id) -> dict:
    if transfer_id not in _transfers:
        raise HTTPException(status_code=404, detail="transfer not found")
    return _transfers[transfer_id]


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)