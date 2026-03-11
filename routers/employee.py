from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from db import get_db
from sqlalchemy import text
from schemas.schemas import TokenData
from passlib.context import CryptContext
from utils import get_current_user

router = APIRouter(prefix="/employee", tags=["employee"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
  
@router.get("/security_questions", summary="Retrieves the security question of a specific employee")
async def get_security_questions(db: AsyncSession = Depends(get_db), current_user: TokenData = Depends(get_current_user)):
  try:
    query = text("""SELECT * FROM security_questions""")
    result = await db.execute(query)
    found = result.mappings().all()
    
    return {"error": 0, "success": True, "security_questions": found}
    
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}
  
@router.get("/validate_identity", summary="Validates the security answer of a specific employee")
async def validate_security_answer(email: str, dob: str, answer: str, db: AsyncSession = Depends(get_db), current_user: TokenData = Depends(get_current_user)):
  try:
    query = text("""SELECT userid FROM dcr_employees WHERE dcr_email = :dcr_email AND dob = :dob""")
    result = await db.execute(query, {"dcr_email": email, "dob": dob})
    found = result.mappings().first()
    
    userid = found["userid"] if found else None
    if userid is None:
      return {"error": 1, "success": False, "msg": "Employee not found with provided email and date of birth"}
    
    
    query = text("""SELECT answer FROM security_question_answers WHERE userid = :userid""")
    result = await db.execute(query, {"userid": userid})
    found = result.mappings().first()
    
    # This validates if they sent the correct answer for their security question, if they did not then we return an error
    if found["answer"] != answer:
      return {"error": 1, "success": False, "msg": "Answer is incorrect"}
    
    # Otherwise their answer is correct, we can allow them to take the next step in resetting their password
    return {"error": 0, "success": True, "msg": "Security answer validated successfully"}
    
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}
  
@router.post("/create_or_update_security_answer", summary="Creates or updates a security answer for a specific employee")
async def create_or_update_security_answer(userid: int, question_id: int, answer: str, db: AsyncSession = Depends(get_db), current_user: TokenData = Depends(get_current_user)):
  try:
    query = text("""SELECT * FROM security_question_answers WHERE userid = :userid AND question_id = :question_id""")
    result = await db.execute(query, {"userid": userid, "question_id": question_id})
    found = result.mappings().first()
    
    if found is None:
      query = text("""INSERT INTO security_question_answers (userid, question_id, answer) VALUES (:userid, :question_id, :answer)""")
      await db.execute(query, {"userid": userid, "question_id": question_id, "answer": answer})
      await db.commit()
    else:
      query = text("""UPDATE security_question_answers SET answer = :answer, question_id = :question_id WHERE userid = :userid""")
      await db.execute(query, {"answer": answer, "userid": userid, "question_id": question_id})
      await db.commit()
        
    # Then we reset the flag
    query = text("UPDATE dcr_employees SET security_question_reset = 0 WHERE userid = :userid")
    await db.execute(query, {"userid": userid})
    await db.commit()
    
    return {"error": 0, "success": True, "msg": "Security answer set successfully"}
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}

@router.put("/update_employee_password", summary="Updates the password of a specific employee")
async def update_employee_password(userid: int, password: str, db: AsyncSession = Depends(get_db), current_user: TokenData = Depends(get_current_user)):
  try:
    hashed_password = pwd_context.hash(password)
    query = text("""UPDATE dcr_employees SET password = :password, password_reset = 0 WHERE userid = :userid""")
    await db.execute(query, {"password": hashed_password, "userid": userid})
    await db.commit()
    return {"error": 0, "success": True, "msg": "Password updated successfully"}
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}
  