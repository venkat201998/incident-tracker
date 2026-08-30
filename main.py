from fastapi import FastAPI
from routers import incidents, pagerduty

app = FastAPI()

app.include_router(incidents.router)
app.include_router(pagerduty.router)

@app.get('/')
def root():
    return 'Hello Root!!'

def __init__():
    print('Hello World!!')

__init__()
