from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
import os

from database import engine, get_db
from models import Base
from auth import authenticate_user, create_access_token, get_current_user
from routes import router

# Создаем таблицы
Base.metadata.create_all(bind=engine)

def init_admin(db: Session):
    from models import User
    from auth import get_password_hash
    
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        admin = User(
            username="admin",
            password_hash=get_password_hash("admin123"),
            full_name="Администратор",
            role="admin"
        )
        db.add(admin)
        db.commit()
        print("✅ Администратор создан: admin / admin123")

@asynccontextmanager
async def lifespan(app: FastAPI):
    db = next(get_db())
    init_admin(db)
    print("🚀 Сервер запущен!")
    yield
    print("🛑 Сервер остановлен!")

app = FastAPI(
    title="📦 Система управления складом",
    description="Полная система для учета товаров, прихода, расхода и загрузки в автомобили",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS - РАЗРЕШАЕМ ВСЕ ЗАПРОСЫ
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роуты
app.include_router(router, prefix="/api")

@app.post("/token", summary="🔐 Вход в систему")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="❌ Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        data={"sub": user.username}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role
        }
    }

@app.get("/", summary="🏠 Главная страница")
async def root():
    return {"message": "✅ Система управления складом работает!"}

@app.get("/me", summary="👤 Информация о пользователе")
async def get_me(current_user = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "role": "Администратор" if current_user.role == "admin" else "Сотрудник"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)