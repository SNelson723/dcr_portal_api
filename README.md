### Virtual Environment Setup
1. python -m venv env
2. env/Scripts/activate
3. pip install -r requirements.txt
4. uvicorn main:app --reload --port (port of your choice, 5000 is typically what I use)

### Database Setup
#### I'm using postgres/pgAdmin4 => ensure you have your correct credentials
#### Place those credentials in a .env file with the matching naming conventions used in db.py
