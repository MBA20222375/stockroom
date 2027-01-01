from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from .models import Item, StockMovement, User
from .schemas import (
    ItemCreate,
    ItemOut,
    LowStockRow,
    MovementCreate,
    MovementOut,
    RegisterRequest,
    TokenRequest,
    TokenResponse,
)
from .security import create_token, hash_password, read_token, verify_password

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Stockroom API", version="1.0.0")
bearer = HTTPBearer(auto_error=False)


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")
    email = read_token(credentials.credentials)
    if email is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unknown user")
    return user


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/auth/register", response_model=TokenResponse, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status_code=409, detail="Email already registered")
    db.add(User(email=payload.email, password_hash=hash_password(payload.password)))
    db.commit()
    return TokenResponse(access_token=create_token(payload.email))


@app.post("/auth/token", response_model=TokenResponse)
def login(payload: TokenRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.scalar(select(User).where(User.email == payload.email))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong email or password")
    return TokenResponse(access_token=create_token(user.email))


@app.get("/items", response_model=list[ItemOut])
def list_items(db: Session = Depends(get_db), _: User = Depends(current_user)) -> list[Item]:
    return list(db.scalars(select(Item).order_by(Item.name)))


@app.post("/items", response_model=ItemOut, status_code=201)
def create_item(
    payload: ItemCreate, db: Session = Depends(get_db), _: User = Depends(current_user)
) -> Item:
    if db.scalar(select(Item).where(Item.sku == payload.sku)):
        raise HTTPException(status_code=409, detail="SKU already exists")
    item = Item(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.post("/items/{item_id}/movements", response_model=MovementOut, status_code=201)
def add_movement(
    item_id: int,
    payload: MovementCreate,
    db: Session = Depends(get_db),
    _: User = Depends(current_user),
) -> StockMovement:
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    if payload.delta == 0:
        raise HTTPException(status_code=422, detail="Delta must not be zero")
    new_quantity = item.quantity + payload.delta
    if new_quantity < 0:
        raise HTTPException(status_code=422, detail="Stock cannot go negative")
    item.quantity = new_quantity
    movement = StockMovement(item_id=item.id, delta=payload.delta, reason=payload.reason)
    db.add(movement)
    db.commit()
    db.refresh(movement)
    return movement


@app.get("/reports/low-stock", response_model=list[LowStockRow])
def low_stock(db: Session = Depends(get_db), _: User = Depends(current_user)) -> list[LowStockRow]:
    rows = db.scalars(select(Item).where(Item.quantity <= Item.reorder_level).order_by(Item.quantity))
    return [LowStockRow(sku=i.sku, name=i.name, quantity=i.quantity, reorder_level=i.reorder_level) for i in rows]
