from pydantic import BaseModel, Field, field_validator


class ProductCreate(BaseModel):
    name : str = Field(min_length=1, max_length=120)
    description : str = Field(min_length=1, max_length=500)
    price : int = Field(gt=0)
    category : str = Field(min_length=1, max_length=500)
    is_available : bool = True
    stock : int = Field(ge=0)

    @field_validator("name", "description", "category")
    @classmethod
    def non_blank_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned :
            raise ValueError("Le champ ne peut pas contenir uniquement des espaces.")
        return cleaned


class ProductUpdate(BaseModel):
    name : str | None = Field(default=None, min_length=1, max_length=120)
    description : str | None = Field(default=None, min_length=1, max_length=500)
    category : str | None = Field(default=None, min_length=1, max_length=500)
    price : int | None = Field(default=None, gt=0)

    @field_validator("name", "description", "category")
    @classmethod
    def clean_optional_field(cls, value : str | None) -> str | None:
        if value is None :
            return None
        cleaned = value.strip()
        if not cleaned :
            raise ValueError("Ce champ ne peut pas contenir uniquement des espaces")
        return cleaned


class ProductResponse(BaseModel):
    
    id: int
    name: str
    description: str
    price: int
    stock: int
    category: str
    is_available: bool
    created_at: str