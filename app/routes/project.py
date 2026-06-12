from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Query
)
from typing import Dict
from bson import ObjectId

from app.schemas.project import (
    ProjectCreateSchema,
    InviteCollaboratorSchema
)
from app.utils.project_roles import (
    get_project_role
)
from app.utils.permissions import (
    has_permission
)
from app.dependencies.auth import get_current_user
from app.database.mongodb import project, users

router = APIRouter(prefix="/projects", tags=["Projects"])

##& --------------------------------------------------------------
#&              Create Project
##& --------------------------------------------------------------
@router.post("/create_project", status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreateSchema,
    current_user: Dict = Depends(get_current_user)
):
    """
    Create a new project
    - Only authenticated users can create projects
    - User becomes the project owner
    """

    new_project = {
        "name": project_data.name,
        "description": project_data.description,
        "members": [
            {
                "email": current_user["email"],
                "role": "Owner"
            }
        ]
    }

    await project.insert_one(new_project)

    return {
        "message": "New Project Created"
    }

##& ----------------------------------------------------------------
#&              Invite Collborators
##& ----------------------------------------------------------------
@router.post("/{project_id}/invite", status_code=status.HTTP_201_CREATED)
async def invite_collab(
    project_id: str,
    payload: InviteCollaboratorSchema,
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
        "invite_user"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    for member in project_data["members"]:
        if member["email"] == payload.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already member"
            )
        
    await project.update_one(
        { "_id": ObjectId(project_id) },
        {
            "$push": {
                "members": {
                    "email": payload.email,
                    "role": payload.role
                }
            }
        }
    )
    # if current_user["email"] not in project_data["collaborators"]:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Not authorized"
    #     )
    
    # existing_user = await users.find_one(
    #     { "email": payload.email }
    # )

    # if not existing_user:
    #     raise HTTPException(
    #         status_code=status.HTTP_404_NOT_FOUND,
    #         detail="User does not exist"
    #     )
    
    # if payload.email in project_data["collaborators"]:
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail="User already collaborator"
    #     )
    
    # await project.update_one(
    #     { "_id": ObjectId(project_id) },
    #     {
    #         "$push": {
    #             "collaborators": payload.email
    #         }
    #     }
    # )

    return {
        "message": "Collaborator added successfully"
    }

##& --------------------------------------------------------------
#&       View all projects that the current user is a part of
##& --------------------------------------------------------------
@router.get("/my-projects", status_code=status.HTTP_201_CREATED)
async def my_project(
    current_user: Dict = Depends(get_current_user)
):
    projects = await project.find(
        { "collaborators": current_user["email"] }
    ).to_list(length=None)

    formatted_projects = []

    for proj in projects:
        formatted_projects.append(
            {
                "project_id": str(proj["_id"]),
                "name": proj["name"],
                "description": proj["description"],
                "owner_email": proj["owner_email"],
                "collaborators": proj["collaborators"],
            }
        )
    
    return {
        "total_projects": len(formatted_projects),
        "projects": formatted_projects
    }

##& ----------------------------------------------------------------
#&              View Project By Project ID
##& ----------------------------------------------------------------
@router.get("/{project_id}")
async def get_project(
    project_id: str,
    current_user: Dict = Depends(get_current_user)
):
    project_data = await project.find_one(
        {"_id": ObjectId(project_id)}
    )

    if not project_data:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    if current_user["email"] not in project_data["collaborators"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    project_data["_id"] = str(project_data["_id"])

    return project_data