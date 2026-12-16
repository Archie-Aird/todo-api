import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
import asyncio


app = FastAPI()
working = True
data = []

file_path = Path("data.json")

# Create the file with an empty list if it doesn't exist
if not file_path.exists():
    file_path.write_text("[]")

# Read and parse the JSON data
content = file_path.read_text().strip()
data = json.loads(content) if content else []

async def update_file():
    print("Upadting file...", end="")
    with open("data.json", "w") as f:
        json.dump(data, f)
    print("Success")

@app.get("/")
def read_status():
    return {"server_online": True, "working": working}

@app.get("/todos/")
def get_tasks():
    return [{"id": n, **x} for n, x in enumerate(data)]

@app.get("/todo/{item_id}", responses={404: {"description": "Task not found"}})
def get_task(item_id: int):
    if 0 <= item_id < len(data):
        return {"id": item_id, **data[item_id]}
    raise HTTPException(status_code=404, detail="Item not found")

@app.post("/todo")
async def make_task(task: str):
    di = {"task": task, "completed": False}
    data.append(di)
    task = asyncio.create_task(update_file())
    return {"id": len(data) - 1, **di}

@app.patch("/todo/mark/{item_id}", responses={404: {"description": "Task not found"}})
async def complete_task(item_id: int, status: bool = True):
    if 0 <= item_id < len(data):
        data[item_id]["completed"] = status
        asyncio.create_task(update_file())
        return {"id": item_id, **data[item_id]}
    raise HTTPException(status_code=404, detail="Item not found")