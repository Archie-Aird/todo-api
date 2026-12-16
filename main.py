import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uvicorn


app = FastAPI()
file_path = Path(__file__).with_name("data.json")

content = file_path.read_text(encoding="utf-8").strip() if file_path.exists() else ""
data = json.loads(content) if content else []

class NewTask(BaseModel):
    task: str = Field(min_length=1)

def save():
    tmp = file_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    os.replace(tmp, file_path)  # swaps the new file in atomically

def check_id(item_id: int):
    if not 0 <= item_id < len(data):
        raise HTTPException(status_code=404, detail="Item not found")

@app.get("/")
def read_status():
    return {"server_online": True}

@app.get("/todos")
async def get_tasks():
    return [{"id": n, **x} for n, x in enumerate(data)]

@app.get("/todos/{item_id}", responses={404: {"description": "Task not found"}})
async def get_task(item_id: int):
    check_id(item_id)
    return {"id": item_id, **data[item_id]}

@app.post("/todos", status_code=201)
async def make_task(body: NewTask):
    data.append({"task": body.task, "completed": False})
    save()
    return {"id": len(data) - 1, **data[-1]}

@app.patch("/todos/{item_id}", responses={404: {"description": "Task not found"}})
async def complete_task(item_id: int, status: bool = True):
    check_id(item_id)
    data[item_id]["completed"] = status
    save()
    return {"id": item_id, **data[item_id]}

if __name__ == "__main__":
    # Pass the 'app' object directly instead of a string like "main:app"
    uvicorn.run(app, host="127.0.0.1", port=8000)
