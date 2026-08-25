from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

items = []

class Item(BaseModel):
    text: str
    is_done: bool = False

@app.get('/')
def root():
    return "Hello Root!!"

@app.post('/items', response_model=list[Item])
def add_item(item: Item):
    items.append(item)
    return items

@app.get('/items/{itemId}', response_model=Item)
def get_item(itemId: int):
    if itemId < len(items):
        return items[itemId]
    else:
        raise HTTPException(status_code=404, detail=f"Item not found")

@app.get('/items', response_model=list[Item])
def get_items(limit: int = 10):
    return items[0: limit]

def __init__():
    print("Hello World!!")

__init__()
