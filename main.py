from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3
import os
import uvicorn

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))  # usa a porta do Render se existir
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

app = FastAPI()

conn = sqlite3.connect(":memory:", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    price REAL,
    in_stock BOOLEAN
)
""")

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
    return {"message": "API com SQLite em memória rodando!"}


@app.get("/items/")
def list_items():
    cursor.execute("SELECT * FROM items")
    rows = cursor.fetchall()
    return [{"id": r[0], "name": r[1], "price": r[2], "in_stock": r[3]} for r in rows]


@app.post("/items/")
def create_item(item: Item):
    cursor.execute(
        "INSERT INTO items (name, price, in_stock) VALUES (?, ?, ?)",
        (item.name, item.price, item.in_stock),
    )
    conn.commit()
    return {"message": "Item criado com sucesso!", "item": item}