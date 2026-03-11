from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from db import get_db
from sqlalchemy import text
from utils import generate_token

router = APIRouter(prefix="/auth", tags=["auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.post('/login')
async def login_user(request: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
  try:
    query = text("""SELECT * FROM dcr_employees WHERE dcr_email = :dcr_email AND is_active = 1""")
    result = await db.execute(query, {"dcr_email": request.username})
    user = result.mappings().first()
    
    if user is None:
      return JSONResponse(status_code=400, content={"success": False, "error": 1, "msg": "Invalid email or password"})
      
    hashed_password = user['password']
    
    if not pwd_context.verify(request.password, hashed_password):
      return JSONResponse(status_code=400, content={"success": False, "error": 1, "msg": "Invalid email or password"})
    
    access_token = generate_token(data={"username": user["dcr_email"]})
    user_return = {
      "email": user["dcr_email"],
      "firstname": user["firstname"],
      "lastname": user["lastname"],
      "role": user["role"],
      "userid": user["userid"],
      "dob": user["dob"],
      "employee_level": user["employee_level"],
      "password_reset": user["password_reset"],
      "security_question_reset": user["security_question_reset"]
    }
    
    return {"access_token": access_token, "token_type": "bearer", "error": 0, "success": True, "user": user_return}
  except Exception as e:
    return JSONResponse(status_code=400, content={"success": False, "error": 1, "msg": str(e)})
