from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Depends, status, Cookie
from jose import jwt, JWTError
from schemas.schemas import TokenData
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

load_dotenv()

# private key for encoding/decoding tokens with algorithm
secret_key = os.getenv('SECRET_KEY')
algorithm = os.getenv("ALGORITHM")
access_token_expire_minutes = 120  # 2 hours

# sets up password hashing and token generation
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login") #points to the login endpoint

# Generates the JWT token
def generate_token(data: dict):
    # makes a copy of the payload
    to_encode = data.copy()
    # Sets the token expiry
    expire = datetime.now(timezone.utc) + timedelta(minutes=access_token_expire_minutes)
    
    # adds the expiry then gets encoded with the secret and algorithm
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=algorithm)
    
    # Then finally return the jwt string for authentication headers
    return encoded_jwt
  
def get_current_user(token: str = Depends(oauth2_scheme)):
    # the exception that gets thrown on error
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid auth credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # extract and decode the JWT token
        payload = jwt.decode(token, secret_key, algorithms=[algorithm])
        # get the username from the payload
        username: str = payload.get("username")
        
        # if the username is not found, raise the exception
        if username is None:
          raise credentials_exception
        
        # grabs the token and returns it
        token_data = TokenData(username=username)
        return token_data
    except JWTError:
        return credentials_exception
    
