import os
from contextlib import asynccontextmanager
from typing import Literal

import psycopg
from fastapi import FastAPI
from psycopg.rows import dict_row
from pydantic import BaseModel, Field


def connect():
    return psycopg.connect(
        host=os.environ["DB_HOST"], dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"],
        row_factory=dict_row,
    )


@asynccontextmanager
async def lifespan(app):
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS complaints (
            id SERIAL PRIMARY KEY,
            category TEXT NOT NULL,
            area TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TIMESTAMPTZ NOT NULL DEFAULT now())""")
    yield


app = FastAPI(lifespan=lifespan)


class Complaint(BaseModel):
    category: Literal["Road", "Water", "Electricity", "Garbage", "Other"]
    area: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=5, max_length=1000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/complaints", status_code=201)
def create(c: Complaint):
    with connect() as db:
        return db.execute(
            "INSERT INTO complaints (category, area, description) "
            "VALUES (%s, %s, %s) RETURNING *",
            (c.category, c.area, c.description),
        ).fetchone()


@app.get("/complaints")
def list_all():
    with connect() as db:
        return db.execute("SELECT * FROM complaints ORDER BY id DESC").fetchall()
