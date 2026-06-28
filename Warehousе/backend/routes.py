from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

from database import get_db
from models import User, Product, Operation, Car, Loading, UserRole
from auth import get_current_user, get_current_admin, get_password_hash

router = APIRouter()

# ============================================================
# Pydantic модели с русскими описаниями
# ============================================================

class UserCreate(BaseModel):
    username: str = Field(description="Логин пользователя", example="ivanov")
    password: str = Field(description="Пароль", example="password123")
    full_name: str = Field(description="Полное имя", example="Иванов Иван")
    role: str = Field(description="Роль (admin - администратор, employee - сотрудник)", example="employee")

class UserResponse(BaseModel):
    id: int = Field(description="ID пользователя")
    username: str = Field(description="Логин")
    full_name: str = Field(description="Полное имя")
    role: str = Field(description="Роль")
    is_active: bool = Field(description="Активен")
    
    class Config:
        from_attributes = True

class ProductCreate(BaseModel):
    name: str = Field(description="Название товара", example="Ноутбук Lenovo")
    description: Optional[str] = Field(default="", description="Описание товара", example="Игровой ноутбук")
    sku: str = Field(description="Артикул (уникальный)", example="LEN-001")
    price: float = Field(default=0.0, description="Цена в тенге", example=450000)
    min_stock: int = Field(default=0, description="Минимальный запас", example=5)

class ProductResponse(BaseModel):
    id: int = Field(description="ID товара")
    name: str = Field(description="Название")
    description: str = Field(description="Описание")
    sku: str = Field(description="Артикул")
    price: float = Field(description="Цена")
    min_stock: int = Field(description="Минимальный запас")
    current_stock: int = Field(description="Текущий остаток")
    
    class Config:
        from_attributes = True

class OperationCreate(BaseModel):
    product_id: int = Field(description="ID товара", example=1)
    type: str = Field(description="Тип операции: income - приход, outcome - расход", example="income")
    quantity: int = Field(description="Количество", example=10)
    note: Optional[str] = Field(default="", description="Примечание", example="Закупка у поставщика")

class OperationResponse(BaseModel):
    id: int
    product_id: int
    user_id: int
    type: str
    quantity: int
    note: str
    created_at: datetime
    product: ProductResponse
    
    class Config:
        from_attributes = True

class CarCreate(BaseModel):
    number: str = Field(description="Государственный номер автомобиля", example="A123BC")
    driver_name: str = Field(description="ФИО водителя", example="Иванов Иван Иванович")
    capacity: int = Field(description="Грузоподъемность (кг)", example=5000)

class CarResponse(BaseModel):
    id: int
    number: str
    driver_name: str
    capacity: int
    is_available: bool
    
    class Config:
        from_attributes = True

class LoadingCreate(BaseModel):
    car_id: int = Field(description="ID автомобиля", example=1)
    product_id: int = Field(description="ID товара", example=1)
    quantity: int = Field(description="Количество для загрузки", example=10)
    loading_date: Optional[datetime] = Field(default=None, description="Дата загрузки")

class LoadingResponse(BaseModel):
    id: int
    car_id: int
    product_id: int
    user_id: int
    quantity: int
    loading_date: datetime
    status: str
    car: CarResponse
    product: ProductResponse
    
    class Config:
        from_attributes = True

# ============================================================
# ПОЛЬЗОВАТЕЛИ
# ============================================================

@router.post("/users", 
    response_model=UserResponse,
    summary="Создать пользователя",
    description="Создание нового пользователя системы. Только для администратора.")
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """
    Создать нового пользователя
    
    Поля:
    - **username**: Логин (уникальный)
    - **password**: Пароль
    - **full_name**: Полное имя
    - **role**: Роль (admin - администратор, employee - сотрудник)
    """
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Пользователь с таким логином уже существует")
    
    new_user = User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        role=UserRole(user_data.role)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get("/users", 
    response_model=List[UserResponse],
    summary="Список пользователей",
    description="Получение списка всех пользователей. Только для администратора.")
def get_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Получить список всех пользователей системы"""
    return db.query(User).all()

# ============================================================
# ТОВАРЫ
# ============================================================

@router.post("/products", 
    response_model=ProductResponse,
    summary="Добавить товар",
    description="Добавление нового товара на склад.")
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Добавить новый товар
    
    Поля:
    - **name**: Название товара
    - **sku**: Артикул (уникальный)
    - **description**: Описание
    - **price**: Цена в тенге
    - **min_stock**: Минимальный запас
    """
    existing_product = db.query(Product).filter(Product.sku == product_data.sku).first()
    if existing_product:
        raise HTTPException(status_code=400, detail="Товар с таким SKU уже существует")
    
    new_product = Product(**product_data.dict())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@router.get("/products", 
    response_model=List[ProductResponse],
    summary="Список товаров",
    description="Получение списка всех товаров на складе.")
def get_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить список всех товаров на складе"""
    return db.query(Product).all()

@router.get("/products/{product_id}", 
    response_model=ProductResponse,
    summary="Информация о товаре",
    description="Получение информации о конкретном товаре по ID.")
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Получить товар по ID
    
    Параметры:
    - **product_id**: ID товара
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    return product

@router.put("/products/{product_id}", 
    response_model=ProductResponse,
    summary="Редактировать товар",
    description="Обновление информации о товаре.")
def update_product(
    product_id: int,
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Обновить товар
    
    Параметры:
    - **product_id**: ID товара для обновления
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    for key, value in product_data.dict().items():
        setattr(product, key, value)
    
    db.commit()
    db.refresh(product)
    return product

@router.delete("/products/{product_id}",
    summary="Удалить товар",
    description="Удаление товара из системы. Только для администратора.")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """
    Удалить товар по ID
    
    Параметры:
    - **product_id**: ID товара для удаления
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    db.delete(product)
    db.commit()
    return {"message": "Товар успешно удален"}

# ============================================================
# ОПЕРАЦИИ (ПРИХОД/РАСХОД)
# ============================================================

@router.post("/operations", 
    response_model=OperationResponse,
    summary="Создать операцию",
    description="Создание операции прихода или расхода товара.")
def create_operation(
    operation_data: OperationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Создать операцию с товаром
    
    Поля:
    - **product_id**: ID товара
    - **type**: Тип операции (income - приход, outcome - расход)
    - **quantity**: Количество
    - **note**: Примечание
    """
    product = db.query(Product).filter(Product.id == operation_data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    if operation_data.type == "outcome" and product.current_stock < operation_data.quantity:
        raise HTTPException(status_code=400, detail="Недостаточно товара на складе")
    
    if operation_data.type == "income":
        product.current_stock += operation_data.quantity
    else:
        product.current_stock -= operation_data.quantity
    
    new_operation = Operation(
        product_id=operation_data.product_id,
        user_id=current_user.id,
        type=operation_data.type,
        quantity=operation_data.quantity,
        note=operation_data.note
    )
    
    db.add(new_operation)
    db.commit()
    db.refresh(new_operation)
    
    new_operation.product = product
    
    return new_operation

@router.get("/operations", 
    response_model=List[OperationResponse],
    summary="История операций",
    description="Получение списка всех операций с товарами.")
def get_operations(
    limit: int = 100,
    skip: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить историю всех операций"""
    return db.query(Operation).order_by(Operation.created_at.desc()).offset(skip).limit(limit).all()

# ============================================================
# АВТОМОБИЛИ
# ============================================================

@router.post("/cars", 
    response_model=CarResponse,
    summary="Добавить автомобиль",
    description="Добавление нового автомобиля в систему.")
def create_car(
    car_data: CarCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """
    Добавить автомобиль
    
    Поля:
    - **number**: Государственный номер автомобиля
    - **driver_name**: ФИО водителя
    - **capacity**: Грузоподъемность в кг
    """
    existing_car = db.query(Car).filter(Car.number == car_data.number).first()
    if existing_car:
        raise HTTPException(status_code=400, detail="Автомобиль с таким номером уже существует")
    
    new_car = Car(**car_data.dict())
    db.add(new_car)
    db.commit()
    db.refresh(new_car)
    return new_car

@router.get("/cars", 
    response_model=List[CarResponse],
    summary="Список автомобилей",
    description="Получение списка всех автомобилей.")
def get_cars(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить список всех автомобилей"""
    return db.query(Car).all()

# ============================================================
# ЗАГРУЗКИ
# ============================================================

@router.post("/loadings", 
    response_model=LoadingResponse,
    summary="Создать загрузку",
    description="Загрузка товара в автомобиль.")
def create_loading(
    loading_data: LoadingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Загрузить товар в автомобиль
    
    Поля:
    - **car_id**: ID автомобиля
    - **product_id**: ID товара
    - **quantity**: Количество для загрузки
    - **loading_date**: Дата загрузки (опционально)
    """
    car = db.query(Car).filter(Car.id == loading_data.car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Автомобиль не найден")
    
    product = db.query(Product).filter(Product.id == loading_data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    if product.current_stock < loading_data.quantity:
        raise HTTPException(status_code=400, detail="Недостаточно товара на складе")
    
    new_loading = Loading(
        car_id=loading_data.car_id,
        product_id=loading_data.product_id,
        user_id=current_user.id,
        quantity=loading_data.quantity,
        loading_date=loading_data.loading_date or datetime.now()
    )
    
    db.add(new_loading)
    
    product.current_stock -= loading_data.quantity
    
    operation = Operation(
        product_id=loading_data.product_id,
        user_id=current_user.id,
        type="outcome",
        quantity=loading_data.quantity,
        note=f"Загрузка в автомобиль {car.number} - Водитель: {car.driver_name}"
    )
    db.add(operation)
    
    db.commit()
    db.refresh(new_loading)
    
    new_loading.car = car
    new_loading.product = product
    
    return new_loading

@router.get("/loadings", 
    response_model=List[LoadingResponse],
    summary="История загрузок",
    description="Получение списка всех загрузок.")
def get_loadings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить историю всех загрузок"""
    return db.query(Loading).order_by(Loading.created_at.desc()).all()

# ============================================================
# СТАТИСТИКА
# ============================================================

@router.get("/dashboard/stats",
    summary="Статистика панели управления",
    description="Получение статистики для главной панели.")
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Получить статистику для панели управления
    
    Возвращает:
    - **total_products**: Всего товаров на складе
    - **total_operations**: Всего операций
    - **total_loadings**: Всего загрузок
    - **recent_operations**: Список последних 10 операций
    - **low_stock_products**: Товары с низким запасом
    """
    total_products = db.query(Product).count()
    total_operations = db.query(Operation).count()
    total_loadings = db.query(Loading).count()
    
    recent_operations = db.query(Operation).order_by(Operation.created_at.desc()).limit(10).all()
    
    low_stock_products = db.query(Product).filter(Product.current_stock <= Product.min_stock).all()
    
    return {
        "total_products": total_products,
        "total_operations": total_operations,
        "total_loadings": total_loadings,
        "recent_operations": [
            {
                "id": op.id,
                "product_name": op.product.name,
                "type": "Приход" if op.type == "income" else "Расход",
                "quantity": op.quantity,
                "created_at": op.created_at
            }
            for op in recent_operations
        ],
        "low_stock_products": [
            {
                "id": p.id,
                "name": p.name,
                "current_stock": p.current_stock,
                "min_stock": p.min_stock
            }
            for p in low_stock_products
        ]
    }