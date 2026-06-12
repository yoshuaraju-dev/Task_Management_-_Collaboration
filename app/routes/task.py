import os
import uuid

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Query,
    UploadFile,
    File,
)
from fastapi.responses import StreamingResponse
from pydantic import UUID4 as uuid4
from bson import ObjectId
from typing import Dict
from datetime import date

from app.schemas.task import (
    TaskCreateSchema,
    TaskAssignSchema,
    TaskStatusUpdateSchema
)
from app.dependencies.auth import get_current_user
from app.database.mongodb import (
    project,
    tasks,
    users,
    file_pointer
)
from app.utils.project_roles import (
    get_project_role,
    is_project_member
)
from app.utils.permissions import (
    has_permission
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
    
    role = get_project_role(
        project_data,
        current_user["email"]
    )
    
    if not has_permission(
        role,
        "create_task"
    ):
        raise HTTPException(
            status_code=403,
            detail="Permission denied"
        )

    # if current_user["email"] not in project_data["collaborators"]:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="You are not a collaborator pf this project"
    #     )
    
    new_task = {
        "title": task_data.title,
        "description": task_data.description,
        "due_date": str(task_data.due_date),
        "priority": task_data.priority,
        "status": "To Do",

        "project_id": project_id,
        "creator_id": str(current_user["_id"]),
        "creator_email": current_user["email"],

        "assigned_to": None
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
@router.put("/assign/{task_id}")
async def assign_task(
    task_id: str,
    payload: TaskAssignSchema,
    current_user: Dict = Depends(get_current_user)
):
    task_data = await tasks.find_one(
        { "_id": ObjectId(task_id) }
    )

    if not task_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    project_data = await project.find_one(
        {
            "_id": ObjectId(task_data["project_id"])
        }
    )

    if not project_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    role = get_project_role(
        project_data,
        current_user["email"]
    )

    if not has_permission(
        role,
        "assign_task"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    if task_data.get("assigned_to") is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task already assigned"
        )
    
    # if current_user["email"] not in project_data["collaborators"]:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Not Authorized"
    #     )
    
    # if task_data["assigned_to"] is not None:
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail="Task already assigned"
    #     )
    
    user = await users.find_one(
        { "email": payload.email }
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if not is_project_member(
        project_data,
        payload.email
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not a project member"
        )
    
    await tasks.update_one(
        { "_id": ObjectId(task_id) },
        {
            "$set": {
                "assigned_to": payload.email
            }
        }
    )

    return {
        "message": "Task assigned successfully",
        "assigned_to": payload.email
    }

##& --------------------------------------------------------------
#&          Update task status
##& --------------------------------------------------------------
@router.put("/status/{task_id}")
async def update_task_status(
    task_id: str,
    payload: TaskStatusUpdateSchema,
    current_user: Dict = Depends(get_current_user)
):
    task_data = await tasks.find_one(
        { "_id": ObjectId(task_id) }
    )

    if not task_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    assigned_user = task_data.get("assigned_to")

    if not assigned_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task has not been assigned yet"
        )
    
    if assigned_user != current_user["email"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the assigned user can update task status"
        )
    
    await tasks.update_one(
        { "_id": ObjectId(task_id) },
        {
            "$set": {
                "status": payload.status
            }
        }
    )

    return {
        "message": "task status updated successfully",
        "new_status": payload.status
    }

##& -------------------------------------------------------------
#&              View Tasks
##& -------------------------------------------------------------
@router.get("/project/{project_id}", status_code=status.HTTP_200_OK)
async def view_project_tsks(
    project_id: str,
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
    
    role = get_project_role(
        project_data,
        current_user["email"]
    )

    if role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # if current_user["email"] not in project_data["collaborators"]:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Access  denied"
    #     )
    
    project_tasks = await tasks.find(
        {
            "project_id": project_id
        }
    ).to_list(length=None)

    for task in project_tasks:
        task["_id"] = str(task["_id"])

    return {
        "project_id": project_id,
        "total_tasks": len(project_tasks),
        "tasks": project_tasks
    }

##& -------------------------------------------------------------
#&              Filter Tasks
##& -------------------------------------------------------------
@router.get("/filter")
async def filter_tasks(
    assigned_to: str | None = Query(None),
    status_filter: str | None = Query(None, alias="status"),
    due_date: date | None = Query(None),
    project_id: str | None = Query(None),

    current_user: Dict = Depends(get_current_user)
):
    query = {}

    user_projects = await project.find(
        {
            "members.email": current_user["email"]
        }
    ).to_list(length=None)

    allowed_protect_ids = [
        str(p["_id"])
        for p in user_projects
    ]

    query["project_id"] = {
        "$in": allowed_protect_ids
    }

    if assigned_to:
        query["assigned_to"] = assigned_to
    
    if status_filter:
        query["status"] = status_filter

    if due_date:
        query["due_date"] = str(due_date)

    if project_id:
        if project_id not in allowed_protect_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        query["project_id"] = project_id
    
    filtered_tasks = await tasks.find(
        query
    ).to_list(length=None)

    for task in filtered_tasks:
        task["_id"] = str(task["_id"])

    return {
        "count": len(filtered_tasks),
        "tasks": filtered_tasks
    }

##& ----------------------------------------------------------------------
#&                  Upload Directory
##& ----------------------------------------------------------------------
@router.post("/{task_id}/attachments")
async def upload_attachments(
    task_id: str,
    file: UploadFile = File(...),
    current_user: Dict = Depends(get_current_user)
):
    task_data = await tasks.find_one(
        { "_id": ObjectId(task_id) }
    )

    if not task_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    project_data = await project.find_one(
        {
            "_id": ObjectId(
                task_data["project_id"]
            )
        }
    )

    role = get_project_role(
        project_data,
        current_user["email"]
    )

    if role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    

    content = await file.read()

    file_id = await file_pointer.upload_from_stream(
        file.filename,
        content
    )

    attachment = {
        "task_id": str(task_id),
        "file_id": str(file_id),
        "file_name": file.filename,
        "content_type": file.content_type,
        "uploaded_by": current_user["email"]
    }

    await tasks.update_one(
        {
            "_id": ObjectId(task_id)
        },
        {
            "$push": {
                "attachments": attachment
            }
        }
    )

    return {
        "message": "Attachment uploaded successfully",
        "attachment": attachment
    }

##& --------------------------------------------------------------
#&              Download Content
##& --------------------------------------------------------------
@router.get("/files/{file_id}")
async def download_files(
    file_id: str
):
    stream = await file_pointer.open_download_stream(
        ObjectId(file_id)
    )

    return StreamingResponse(
        stream,
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f"attachment; filename={stream.filename}"
        }
    )