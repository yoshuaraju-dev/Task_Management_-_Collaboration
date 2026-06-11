# Task Management & Collaboration Platform

A RESTful Task Management & Collaboration Platform built using **FastAPI** and **MongoDB**. The application allows users to create projects, collaborate with team members, manage tasks, assign responsibilities, and track progress securely using JWT authentication.

---

##  Features

###  Authentication & Authorization

* User Registration
* User Login
* JWT Token Authentication
* Password Hashing using Argon2
* Password Reset via Email
* Protected Routes

###  Project Management

* Create Projects
* View User Projects
* Invite Existing Users as Collaborators
* Restrict Project Access to Members Only
* Prevent Duplicate Collaborator Invitations

###  Task Management

* Create Tasks within Projects
* Assign Tasks to Collaborators
* Update Task Status
* View Project Tasks
* Filter Tasks by:

  * Assignee
  * Status
  * Due Date
  * Project

###  Email Service

* Password Reset Email Support
* Secure Email-Based Password Recovery

---

##  Tech Stack

| Technology       | Purpose             |
| ---------------- | ------------------- |
| FastAPI          | Backend Framework   |
| MongoDB          | Database            |
| PyMongo / Motor  | MongoDB Integration |
| JWT              | Authentication      |
| Passlib (Argon2) | Password Hashing    |
| Pydantic         | Data Validation     |
| Uvicorn          | ASGI Server         |

---

##  Project Structure

```bash
.
├── README.md
├── app
│   ├── core
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── database
│   │   └── mongodb.py
│   │
│   ├── dependencies
│   │   └── auth.py
│   │
│   ├── routes
│   │   ├── auth.py
│   │   ├── project.py
│   │   └── task.py
│   │
│   ├── schemas
│   │   ├── auth.py
│   │   ├── project.py
│   │   └── task.py
│   │
│   ├── services
│   │   └── email_service.py
│   │
│   └── main.py
│
└── test.py
```

---

##  Functional Requirements

### Module 1: User Authentication

#### Register User

* Create account using email and password
* Prevent duplicate registrations
* Store passwords securely using hashing

#### Login User

* Authenticate users
* Generate JWT access tokens
* Access protected APIs

#### Password Reset

* Send password reset email
* Update password securely

---

### Module 2: Project Management

#### Create Project

Project contains:

* Project Name
* Description
* Owner Information
* Collaborator List

#### Invite Collaborators

* Invite existing users
* Validate user existence
* Prevent duplicate invitations

#### View Projects

* View projects where the user is a collaborator
* Restrict access to project members

---

### Module 3: Task Management

#### Create Task

Task contains:

* Title
* Description
* Due Date
* Priority
* Status
* Project Reference
* Creator Information

#### Assign Task

* Assign to collaborators
* Self-assignment supported
* Prevent duplicate assignment

#### Update Task Status

Available statuses:

* To Do
* In Progress
* Done

Only the assigned user can update status.

#### View Tasks

* View all tasks within a project
* Restrict access to project members

#### Filter Tasks

Filter by:

* Assignee
* Due Date
* Status
* Project

---

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/your-username/task-management-platform.git

cd task-management-platform
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux/macOS

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=task_management

SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

SMTP_EMAIL=your_email@gmail.com
SMTP_PASSWORD=your_app_password

RESEND_API_KEY= --KEY--
FROM_EMAIL= --EMAIL--
```

### 5. Start MongoDB

```bash
mongod
```

### 6. Run FastAPI Server

```bash
uvicorn app.main:app --reload
```

Server runs at:

```text
http://127.0.0.1:8000
```

---

## 📚 API Documentation

### Swagger UI

```text
http://127.0.0.1:8000/docs
```

## 🗄️ Database Collections

### Users Collection

```json
{
  "_id": "ObjectId",
  "username": "john",
  "email": "john@example.com",
  "hashed_password": "hashed_password"
}
```

### Projects Collection

```json
{
  "_id": "ObjectId",
  "name": "Project Alpha",
  "description": "Project Description",
  "owner_id": "user_id",
  "owner_email": "user_email",
  "collaborators": [
    "user_id_1",
    "user_id_2"
  ]
}
```

### Tasks Collection

```json
{
  "_id": "ObjectId",
  "title": "Create Login API",
  "description": "Implement JWT Authentication",
  "due_date": "2026-06-30",
  "priority": "High",
  "status": "To Do",
  "project_id": "project_id",
  "creator_id": "user_id",
  "creator_email": "user_email",
  "assigned_to": "user_email"
}
```

---

## API Endpoints

### Authentication

| Method | Endpoint              | Description      |
| ------ | --------------------- | ---------------- |
| POST   | /auth/register        | Register User    |
| POST   | /auth/login           | Login User       |
| POST   | /auth/forgot-password | Send Reset Email |
| POST   | /auth/reset-password  | Reset Password   |
| GET    | /auth/me              | Get Current user |

### Projects

| Method | Endpoint                      | Description         |
| ------ | ----------------------------- | ------------------- |
| POST   | /projects/create_project      | Create Project      |
| GET    | /projects/my-projects         | Get User Projects   |
| POST   | /projects/{project_id}/invite | Invite Collaborator |
| GET    | /projects/{project_id}        | Get Project Details |

### Tasks

| Method | Endpoint                    | Description       |
| ------ | --------------------------- | ----------------- |
| POST   | /tasks/{project_id}         | Create Task       |
| PUT    | /tasks/assign/{task_id}     | Assign Task       |
| PUT    | /tasks/status/{task_id}     | Update Status     |
| GET    | /tasks/project/{project_id} | Get Project Tasks |
| GET    | /tasks/filter               | Filter Tasks      |

---

## Security

* JWT Authentication
* Password Hashing (Argon2)
* Protected Endpoints
* Project Membership Verification
* Task Ownership Validation
* Email-Based Password Recovery
