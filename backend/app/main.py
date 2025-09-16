from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from backend.app.api.routers import auth, endpoints, history, reports, notifications
from backend.app.core.websocket import router as ws_router
from backend.app.app_init import init_db

init_db()
app = FastAPI(title="PingTower", version="1.0.0")

# API routes
app.include_router(auth.router)
app.include_router(endpoints.router)
app.include_router(history.router)
app.include_router(reports.router)
app.include_router(notifications.router)
app.include_router(ws_router)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/endpoint/{endpoint_id}", response_class=HTMLResponse)
def endpoint_detail(request: Request, endpoint_id: int):
    return templates.TemplateResponse("endpoint_detail.html", {"request": request, "endpoint_id": endpoint_id})
