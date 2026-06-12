PERMISSIONS = {
        "Owner": [
            "invite_user",
            "create_task",
            "assign_task",
            "update_task"
        ],
        "Admin": [
            "invite_user",
            "create_task",
            "assign_task",
            "update_task",
        ],
        "Member": [
            "create_task"
        ],
        "Viewer": []
    }

def has_permission(
        role: str,
        permission: str
):
    return permission in PERMISSIONS.get(role, [])