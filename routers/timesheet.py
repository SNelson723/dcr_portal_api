from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from db import get_db
from sqlalchemy import text
from pydantic import BaseModel
from datetime import datetime

from schemas.schemas import TokenData
from utils import get_current_user

class Timesheet_Day(BaseModel):
  id: int
  user_id: int
  week_ending: str
  work_date: str
  location: str
  call_type: str
  start_time: str
  end_time: str
  site_time: float
  travel_time: float
  total_time: float
  work_order: str | None = None
  remarks: str | None = None
    
router = APIRouter(prefix="/timesheet", tags=["timesheet"])

# For getting all the recorded work days given the user's id and week ending date
@router.get("/week_ending", summary="Retrieves the list of recorded days for the specified user and week ending date")
async def get_timesheet(user_id: int, week_ending: str, db: AsyncSession = Depends(get_db), current_user: TokenData = Depends(get_current_user)):
    try:
      if user_id is None or week_ending is None:
        return {"error": 1, "success": False, "msg": "Missing required parameters"}
      
      parsed_date = datetime.strptime(week_ending, "%m/%d/%Y").date()
      query = text("""SELECT * FROM timesheet WHERE user_id = :user_id AND week_ending = :week_ending""")
      result = await db.execute(query, {'user_id': user_id, 'week_ending': parsed_date})
      rows = [dict(row) for row in result.mappings().all()]
      
      rows = sorted(rows, key=lambda x: x['work_date'])
      
      converted_rows = []
      for row in rows:
        row['week_ending'] = row['week_ending'].strftime("%m/%d/%Y")
        row['work_date'] = row['work_date'].strftime("%m/%d/%Y")
        converted_rows.append(row)
        
      return {"error": 0, "success": True, "week_days": converted_rows}
    except Exception as e:
      return {"error": 2, "success": False, "msg": str(e)}
    
# For adding a day
@router.post("/add_day", summary="Adds a new timesheet day for the specified user")
async def add_timesheet_day(timesheet_day: Timesheet_Day, db: AsyncSession = Depends(get_db), current_user: TokenData = Depends(get_current_user)):
    try:
      query = text("""INSERT INTO timesheet (user_id, week_ending, work_date, location, call_type, start_time, end_time, site_time, travel_time, total_time, work_order, remarks) 
                      VALUES (:user_id, :week_ending, :work_date, :location, :call_type, :start_time, :end_time, :site_time, :travel_time, :total_time, :work_order, :remarks)""")
      
      week_ending = datetime.strptime(timesheet_day.week_ending, "%m/%d/%Y").date()
      work_date = datetime.strptime(timesheet_day.work_date, "%m/%d/%Y").date()
      
      await db.execute(query, {
        "user_id": timesheet_day.user_id,
        "week_ending": week_ending,
        "work_date": work_date,
        "location": timesheet_day.location,
        "call_type": timesheet_day.call_type,
        "start_time": timesheet_day.start_time,
        "end_time": timesheet_day.end_time,
        "site_time": timesheet_day.site_time,
        "travel_time": timesheet_day.travel_time,
        "total_time": timesheet_day.total_time,
        "work_order": timesheet_day.work_order,
        "remarks": timesheet_day.remarks
      })
      
      await db.commit()
      return {"error": 0, "success": True, "msg": "Timesheet day added successfully"}
    except Exception as e:
      return {"error": 2, "success": False, "msg": str(e)}
  
@router.put("/update_day", summary="Updates an existing timesheet day for the specified user")
async def update_timesheet_day(timesheet_day: Timesheet_Day, db: AsyncSession = Depends(get_db), current_user: TokenData = Depends(get_current_user)):
    try:
      query = text("""UPDATE timesheet SET 
                        week_ending = :week_ending,
                        work_date = :work_date,
                        location = :location,
                        call_type = :call_type,
                        start_time = :start_time,
                        end_time = :end_time,
                        site_time = :site_time,
                        travel_time = :travel_time,
                        total_time = :total_time,
                        work_order = :work_order,
                        remarks = :remarks
                      WHERE id = :id AND user_id = :user_id AND work_date = :work_date AND week_ending = :week_ending""")
      
      week_ending = datetime.strptime(timesheet_day.week_ending, "%m/%d/%Y").date()
      work_date = datetime.strptime(timesheet_day.work_date, "%m/%d/%Y").date()
      
      await db.execute(query, {
        "id": timesheet_day.id,
        "user_id": timesheet_day.user_id,
        "week_ending": week_ending,
        "work_date": work_date,
        "location": timesheet_day.location,
        "call_type": timesheet_day.call_type,
        "start_time": timesheet_day.start_time,
        "end_time": timesheet_day.end_time,
        "site_time": timesheet_day.site_time,
        "travel_time": timesheet_day.travel_time,
        "total_time": timesheet_day.total_time,
        "work_order": timesheet_day.work_order,
        "remarks": timesheet_day.remarks
      })
      
      await db.commit()
      return {"error": 0, "success": True, "msg": "Timesheet day updated successfully"}
    except Exception as e:
      return {"error": 2, "success": False, "msg": str(e)}
  
@router.delete("/delete_day", summary="Deletes a timesheet day for the specified user")
async def delete_timesheet_day(id: int, user_id: int, db: AsyncSession = Depends(get_db), current_user: TokenData = Depends(get_current_user)):
    try:      
      query = text("""DELETE FROM timesheet WHERE id = :id AND user_id = :user_id""")
      await db.execute(query, {
        "id": id,
        "user_id": user_id
      })
      
      await db.commit()
      return {"error": 0, "success": True, "msg": "Timesheet day deleted successfully"}
    except Exception as e:
      return {"error": 2, "success": False, "msg": str(e)}
  
@router.delete("/delete_week", summary="Deletes all timesheet days for the specified user and week ending date")
async def delete_timesheet_week(user_id: int, week_ending: str, db: AsyncSession = Depends(get_db), current_user: TokenData = Depends(get_current_user)):
    try:
      week_ending = datetime.strptime(week_ending, "%m/%d/%Y").date()
      
      query = text("""DELETE FROM timesheet WHERE user_id = :user_id AND week_ending = :week_ending""")
      await db.execute(query, {
        "user_id": user_id,
        "week_ending": week_ending
      })
      
      await db.commit()
      return {"error": 0, "success": True, "msg": "Timesheet week deleted successfully"}
    except Exception as e:
      return {"error": 2, "success": False, "msg": str(e)}
