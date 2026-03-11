from fastapi import APIRouter, Depends, Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from db import get_db
from routers import sales
from datetime import datetime

router = APIRouter(prefix="/sales", tags=["sales"])

@router.get("/")
async def get_sales(startdate: str, enddate: str, storenumber: str, request: Request, db: AsyncSession = Depends(get_db)):
    try:
        if startdate is None:
            return {'error': 1, 'success': False, 'msg': 'Missing start date'}
        else:
            startdate = datetime.strptime(startdate, '%m/%d/%Y').date()

        if enddate is None:
            return {'error': 1, 'success': False, 'msg': 'Missing end date'}
        else:
            enddate = datetime.strptime(enddate, '%m/%d/%Y').date()

        user_agent = request.headers.get('User-Agent')
        ip_address = request.client.host
        
        query = 'SELECT * FROM usp_get_sales(:startdate, :enddate, :storenumber, :app_name, :endpoint, :userid, :ip_address, :user_agent)'
        
        result = await db.execute(text(query), {
          'startdate': startdate,
          'enddate': enddate,
          'storenumber': storenumber,
          'app_name': 'Test API',
          'endpoint': '/sales',
          'userid': '1',
          'ip_address': ip_address,
          'user_agent': user_agent
        })

        # Web log wont insert without a commit
        await db.commit()
        
        rows = [dict(row) for row in result.mappings().all()]
        return {"error": 0, "success": True, "sales": rows}
    except Exception as e:
        return {"error": 1, "success": False, "msg": str(e)}