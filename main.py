from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, employee, timesheet, admin

app = FastAPI(
  title="DCR Portal API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router = APIRouter()

@router.get("/")
def read_root():
    return "Welcome to DCR Timesheet API. Please use the /docs endpoint for API documentation."

app.include_router(router)  # Include the root router
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(employee.router)
app.include_router(timesheet.router)

# uvicorn main:app --reload --port 5000