from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ItemCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=255)
    unit: str = "pcs"
    reorder_level: int = Field(default=0, ge=0)


class ItemOut(BaseModel):
    id: int
    sku: str
    name: str
    unit: str
    quantity: int
    reorder_level: int

    model_config = {"from_attributes": True}


class MovementCreate(BaseModel):
    delta: int = Field(description="Positive to receive stock, negative to issue stock")
    reason: str = ""


class MovementOut(BaseModel):
    id: int
    item_id: int
    delta: int
    reason: str

    model_config = {"from_attributes": True}


class LowStockRow(BaseModel):
    sku: str
    name: str
    quantity: int
    reorder_level: int
