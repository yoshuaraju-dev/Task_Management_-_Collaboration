from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from bson import ObjectId
from typing import Dict

from app.schemas.task import (
    TaskCreateSchema,
    TaskAssignSchema
)
from app.dependencies.auth import get_current_user
from app.database.mongodb import (
    project,
    tasks
)

router = APIRouter(prefix="/tasks", tags=["Tasks"])

##& -------------------------------------------------------------
#&          CREATE TASKS
##& -------------------------------------------------------------
@router.post(
    "/project/{project_id}",
    status_code=status.HTTP_201_CREATED
)
async def create_task(
    project_id: str,
    task_data: TaskCreateSchema,
    current_user: Dict = Depends(get_current_user)
):
    project_data = await project.find_one(
        { "_id": ObjectId(project_id) }
    )

    if not project_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    if current_user["email"] not in project_data["collaborators"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a collaborator pf this project"
        )
    
    new_task = {
        "title": task_data.title,
        "description": task_data.description,
        "due_date": str(task_data.due_date),
        "priority": task_data.priority,
        "status": "To Do",

        "project_id": project_id,
        "creator_id": str(current_user["_id"]),
        "creator_email": current_user["email"],

        "assigned-to": None
    }

    result = await tasks.insert_one(
        new_task
    )

    return {
        "message": "Task created successfully",
        "task_id":str(result.inserted_id)
    }

##& --------------------------------------------------------------
#&              Assign Task
##& --------------------------------------------------------------
# @router.put("/assign/{task_id}")
# async def assign_task(
#     task_id
# )