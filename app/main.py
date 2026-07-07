from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
from typing import List
import secrets

from app import models, database, auth, ocr_service

# Create tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Nexus OCR Hub API")

templates = Jinja2Templates(directory="app/templates")

@app.on_event("startup")
def on_startup():
    db = database.SessionLocal()
    try:
        auth.init_admin_user(db)
    finally:
        db.close()

# --- OCR API Endpoint ---
@app.post("/api/v1/ocr")
async def process_ocr(
    files: List[UploadFile] = File(...),
    api_key: models.ApiKey = Depends(auth.verify_api_key)
):
    results = []
    for file in files:
        contents = await file.read()
        try:
            text = ocr_service.process_image_ocr(contents, api_key.data_format)
            results.append({"filename": file.filename, "text": text})
        except Exception as e:
            results.append({"filename": file.filename, "error": str(e)})
            
    return {"status": "success", "data_format": api_key.data_format, "results": results}

# --- Dashboard API Endpoints ---
@app.post("/api/v1/auth/login")
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not auth.verify_password(password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/v1/keys")
def list_keys(db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    keys = db.query(models.ApiKey).all()
    return [
        {
            "id": k.id,
            "name": k.name,
            "data_format": k.data_format,
            "prefix": k.prefix,
            "created_at": k.created_at
        } for k in keys
    ]

@app.post("/api/v1/keys")
def create_key(name: str = Form(...), data_format: str = Form(...), db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    raw_key = f"sk_{secrets.token_urlsafe(24)}"
    hashed_key = auth.get_password_hash(raw_key)
    prefix = raw_key[:11]
    
    new_key = models.ApiKey(hashed_key=hashed_key, prefix=prefix, name=name, data_format=data_format)
    db.add(new_key)
    db.commit()
    db.refresh(new_key)
    
    return {
        "id": new_key.id,
        "name": new_key.name,
        "data_format": new_key.data_format,
        "prefix": new_key.prefix,
        "raw_key": raw_key,
        "created_at": new_key.created_at
    }

@app.delete("/api/v1/keys/{key_id}")
def delete_key(key_id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    key = db.query(models.ApiKey).filter(models.ApiKey.id == key_id).first()
    if not key:
        raise HTTPException(status_code=404, detail="Key not found")
    db.delete(key)
    db.commit()
    return {"status": "deleted"}

@app.get("/api/v1/users")
def list_users(db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    users = db.query(models.User).all()
    return [{"id": u.id, "username": u.username} for u in users]

@app.post("/api/v1/users")
def create_user(username: str = Form(...), password: str = Form(...), db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    existing = db.query(models.User).filter(models.User.username == username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = auth.get_password_hash(password)
    new_user = models.User(username=username, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    return {"status": "created"}

@app.delete("/api/v1/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Prevent deleting yourself
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot delete your currently active account")
        
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    db.delete(user)
    db.commit()
    return {"status": "deleted"}

@app.put("/api/v1/users/{user_id}/password")
def update_user_password(user_id: int, new_password: str = Form(...), db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    user.hashed_password = auth.get_password_hash(new_password)
    db.commit()
    return {"status": "password updated"}

# --- Dashboard HTML Pages ---
@app.get("/", response_class=HTMLResponse)
@app.get("/dashboard", response_class=HTMLResponse)
def read_dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})
