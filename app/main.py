from fastapi import FastAPI

from app.routes.auth import router as auth_router
from app.routes.project import router as project_router
from app.routes.task import router as task_router

app = FastAPI()

app.include_router(auth_router)
app.include_router(project_router)
app.include_router(task_router)
