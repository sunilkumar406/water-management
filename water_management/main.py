from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import sqlite3

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

def get_db():
    return sqlite3.connect("water.db")

# Create table
conn = get_db()
conn.execute("""
CREATE TABLE IF NOT EXISTS water_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    amount REAL
)
""")
conn.close()

@app.get("/", response_class=HTMLResponse)
def home():
    with open("templates/index.html") as f:
        return f.read()

@app.get("/usage")
def get_usage():
    conn = get_db()
    rows = conn.execute("SELECT date, amount FROM water_usage").fetchall()
    total = conn.execute("SELECT SUM(amount) FROM water_usage").fetchone()[0]
    conn.close()

    return {
        "records": [{"date": r[0], "amount": r[1]} for r in rows],
        "total": total or 0
    }

@app.post("/usage")
def add_usage(data: dict):
    conn = get_db()
    conn.execute(
        "INSERT INTO water_usage (date, amount) VALUES (?, ?)",
        (data["date"], data["amount"])
    )
    conn.commit()
    conn.close()
    return {"message": "Water usage added"}
