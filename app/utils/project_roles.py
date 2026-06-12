def get_project_member(
        project_data,
        email: str
):
    for member in project_data.get("members", []):
        if member["email"] == email:
            return member
        
    return None

def get_project_role(
        project_data,
        email:str
):
    member = get_project_member(
        project_data,
        email
    )

    if member:
        return member["role"]
    
    return None

def is_project_member(
        project_data,
        email: str
):
    for member in project_data.get("members", []):
        if member["email"] == email:
            return True
        
    return False