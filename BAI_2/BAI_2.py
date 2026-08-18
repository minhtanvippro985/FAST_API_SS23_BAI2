from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer

app = FastAPI()

ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

TOKENS = {
    "admin-token": {
        "username": "admin01",
        "role": "admin",
        "password" : "12345",
        "is_active": True,
    },
    "user-token": {
        "username": "student01",
        "role": "user",
        "password" : "12345",
        "is_active": True,
    },
    "locked-token": {
        "username": "locked01",
        "role": "user",
        "password" : "12345",
        "is_active": False,
    },
}


@app.middleware("http")
async def system_header_and_options_middleware(request: Request, call_next):
    
    response = await call_next(request)
    response.headers["X-System-Name"] = "Learning Management System"
    return response


def get_current_user(token: str = Depends(oauth2_scheme)):
    user = TOKENS.get(token)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )

    if not user.get("is_active", True):
        raise HTTPException(
            status_code=403,
            detail="Account is locked",
        )

    return user


def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin permission required",
        )
    return current_user



@app.get("/health")
def health_check():
    return {"status": "UP"}


@app.get("/courses")
def get_courses(current_user: dict = Depends(get_current_user)):
    return {
        "items": [
            {"id": 1, "name": "FastAPI Basic"},
            {"id": 2, "name": "FastAPI Security"},
        ]
    }

# @app.get("/courses")
# def get_courses():
#     return {
#         "items": [
#             {"id": 1, "name": "FastAPI Basic"},
#             {"id": 2, "name": "FastAPI Security"},
#         ]
#     }


# @app.get("/login")
# def login_user(username:str , password:str):
    


@app.delete("/admin/courses/{course_id}")
def delete_course(
    course_id: int,
    current_user: dict = Depends(require_admin),
):
    return {
        "message": f"Course {course_id} has been deleted",
        "deleted_by": current_user["username"],
    }



