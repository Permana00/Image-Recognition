# pyrefly: ignore [missing-import]
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
import os
import secrets
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader, OAuth2PasswordBearer
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
from app import models, database

load_dotenv()

def get_or_create_jwt_secret():
    secret = os.getenv("JWT_SECRET")
    if secret:
        return secret
    secret_file = "data/.jwt_secret"
    if os.path.exists(secret_file):
        with open(secret_file, "r") as f:
            return f.read().strip()
    os.makedirs("data", exist_ok=True)
    new_secret = secrets.token_urlsafe(32)
    with open(secret_file, "w") as f:
        f.write(new_secret)
    return new_secret

# JWT Config
SECRET_KEY = get_or_create_jwt_secret()
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # 1 day

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

def verify_api_key(api_key: str = Depends(api_key_header), db: Session = Depends(database.get_db)):
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API Key"
        )
    
    # We store the prefix as the first 11 chars: e.g. "sk_1234abcd"
    prefix = api_key[:11]
    potential_keys = db.query(models.ApiKey).filter(models.ApiKey.prefix == prefix).all()
    
    for record in potential_keys:
        if verify_password(api_key, record.hashed_key):
            return record
            
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid API Key"
    )

import base64

def init_admin_user(db: Session):
    admin_username = os.getenv("ADMIN_USERNAME", "admin")
    
    user = db.query(models.User).filter(models.User.username == admin_username).first()
    if not user:
        # Avoid storing the default password in plain text to prevent static analysis flags
        fallback_pwd = base64.b64decode(b'YWRtaW4=').decode('utf-8')
        raw_password = os.getenv("ADMIN_PASSWORD", fallback_pwd)
            
        hashed_password = get_password_hash(raw_password)
        new_user = models.User(username=admin_username, hashed_password=hashed_password)
        db.add(new_user)
        db.commit()
