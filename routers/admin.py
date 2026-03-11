from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from db import get_db
from sqlalchemy import text
from schemas.schemas import TokenData, Employee
from passlib.context import CryptContext
from utils import get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.get("/all_employees", summary="Retrieves all employees in the company")
async def get_all_employees(employee_level: int, db: AsyncSession = Depends(get_db), admin: TokenData = Depends(get_current_user)):
  try:
    query = text("SELECT userid, firstname, lastname, role, dcr_email, employee_level, dob, password_reset, security_question_reset FROM dcr_employees WHERE is_active = 1 AND employee_level <= :employee_level")
    result = await db.execute(query, {"employee_level": employee_level})
    employees = result.mappings().all()
    return {"error": 0, "success": True, "employees": employees}
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}


@router.post("/create_new_employee")
async def create_new_employee(req: Employee, db:AsyncSession = Depends(get_db), admin: TokenData = Depends(get_current_user)):
  try:
    query = text("SELECT * FROM dcr_employees WHERE dcr_email = :dcr_email")
    result = await db.execute(query, {"dcr_email": req.dcr_email})
    found = result.mappings().first()
    
    if found is not None:
      return {"error": 1, "success": False, "msg": "Email already exists"}
    
    userid = 1
    query = text("SELECT MAX(userid) as userid FROM dcr_employees")
    result = await  db.execute(query)
    found = result.fetchone()
    
    if found:
      userid = found.userid + 1
      
    hashed_password = pwd_context.hash(req.password)
      
    query = text("""INSERT INTO dcr_employees (userid, role, firstname, lastname, password, dcr_email, employee_level, dob) 
                    VALUES (:userid, :role, :firstname, :lastname, :password, :dcr_email, :employee_level, :dob)""")
    
    await db.execute(query, {
      "userid": userid,
      "role": req.role,
      "firstname": req.firstname,
      "lastname": req.lastname,
      "password": hashed_password,
      "dcr_email": req.dcr_email,
      "employee_level": req.employee_level,
      "dob": req.dob
    })
    
    await db.commit()
    return {"error": 0, "success": True, "msg": f"User for {req.firstname} {req.lastname} successfully created"}
    
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}
  
@router.put("/update_employee", summary="Updates the information of a specific employee")
async def update_employee(req: Employee, db: AsyncSession = Depends(get_db), admin: TokenData = Depends(get_current_user)):
  try:
    query = text("""UPDATE dcr_employees SET role = :role, firstname = :firstname, lastname = :lastname, employee_level = :employee_level, dob = :dob WHERE userid = :userid""")
    await db.execute(query, {
      "role": req.role,
      "firstname": req.firstname,
      "lastname": req.lastname,
      "dcr_email": req.dcr_email,
      "employee_level": req.employee_level,
      "dob": req.dob,
      "userid": req.userid
    })
    await db.commit()
    
    return {"error": 0, "success": True, "msg": f"User for {req.firstname} {req.lastname} successfully updated"}
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}
  
@router.put("/reset_password_flag", summary="Resets the password reset flag for an employee")
async def reset_password_flag(employee_id: int, db: AsyncSession = Depends(get_db), admin: TokenData = Depends(get_current_user)):
  try:
    query = text("UPDATE dcr_employees SET password_reset = 1 WHERE userid = :employee_id")
    await db.execute(query, {"employee_id": employee_id})
    await db.commit()
    return {"error": 0, "success": True, "msg": f"Password flag reset"}
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}
  
@router.put("/reset_security_question_flag", summary="Resets the security question reset flag for an employee")
async def reset_security_question_flag(employee_id: int, db: AsyncSession = Depends(get_db), admin: TokenData = Depends(get_current_user)):
  try:
    query = text("UPDATE dcr_employees SET security_question_reset = 1 WHERE userid = :employee_id")
    await db.execute(query, {"employee_id": employee_id})
    await db.commit()
    return {"error": 0, "success": True, "msg": f"Security question flag reset"}
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}
  
@router.delete("/remove_employee", summary="Removes an employee from the company")
async def remove_employee(employee_id: int, db: AsyncSession = Depends(get_db), admin: TokenData = Depends(get_current_user)):
  try:
    query = text("UPDATE dcr_employees SET is_active = 0 WHERE userid = :employee_id")
    await db.execute(query, {"employee_id": employee_id})
    
    query = text("DELETE FROM security_question_answers WHERE userid = :employee_id")
    await db.execute(query, {"employee_id": employee_id})
    
    await db.commit()
    return {"error": 0, "success": True, "msg": f"Employee removed successfully"}
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}
  
@router.get("/get_employee_levels", summary="Retrieves the employee levels of all employees")
async def get_employee_levels(db: AsyncSession = Depends(get_db), admin: TokenData = Depends(get_current_user)):
  try:
    query = text("SELECT id, level FROM employee_levels")
    result = await db.execute(query)
    found = result.mappings().all()
    
    return {"error": 0, "success": True, "employee_levels": found}
  except Exception as e:
    return {"error": 2, "success": False, "msg": str(e)}