# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI(title="API de Teste", version="1.0", description="FastAPI + SQLite + CORS")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


DB_FILE = "database.db"  

conn = sqlite3.connect(DB_FILE, check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    in_stock BOOLEAN NOT NULL
)
""")
conn.commit()

cursor.execute("SELECT COUNT(*) FROM items")
count = cursor.fetchone()[0]

if count == 0:
    cursor.executemany(
        "INSERT INTO items (name, price, in_stock) VALUES (?, ?, ?)",
        [
            ("Notebook", 3500.00, True),
            ("Teclado Mecânico", 250.00, True),
            ("Monitor", 1200.50, False),
        ]
    )
    conn.commit()

class Item(BaseModel):
    name: str
    price: float
    in_stock: bool = True


@app.get("/")
def root():
    return {"message": "API FastAPI + SQLite rodando!"}

@app.get("/items/")
def list_items():
    cursor.execute("SELECT id, name, price, in_stock FROM items")
    rows = cursor.fetchall()
    return [{"id": r[0], "name": r[1], "price": r[2], "in_stock": bool(r[3])} for r in rows]

@app.post("/items/")
def create_item(item: Item):
    cursor.execute(
        "INSERT INTO items (name, price, in_stock) VALUES (?, ?, ?)",
        (item.name, item.price, item.in_stock),
    )
    conn.commit()
    return {"message": "Item criado com sucesso!", "item": item}

@app.get("/items/{item_id}")
def get_item(item_id: int):
    cursor.execute("SELECT id, name, price, in_stock FROM items WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    if not row:
        return {"error": "Item não encontrado"}
    return {"id": row[0], "name": row[1], "price": row[2], "in_stock": bool(row[3])}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))  
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
