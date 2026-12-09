from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


def _clean_service_type(value: str):
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("service_type cannot be empty or whitespace")
    return cleaned

def _clean_description(value: str | None):
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None  # will turn into "" or "   " into None

class LogCreate(BaseModel):
    service_type: str
    description: str | None = None
    mileage_km: int
    cost: Decimal
    service_date: date

    @field_validator("service_type")
    @classmethod
    def check_service_type(cls, value: str):
        
        value = value.strip()
        if len(value) < 1 or len(value) > 30:
            raise ValueError("service_type must be 1 to 30 characters")
        return value

    @field_validator("mileage_km")
    @classmethod
    def check_mileage(cls, value: int):
        
        if value < 0:
            raise ValueError("mileage_km cannot be negative")
        return value

    @field_validator("cost")
    @classmethod
    
    def check_cost(cls, value: Decimal):
        
        if value < 0:
            raise ValueError("cost cannot be negative")
        return value
    
class LogUpdate(BaseModel):
    service_type: str | None = None
    description: str | None = None
    mileage_km: int | None = None
    cost: Decimal | None = None
    service_date: date | None = None

    @field_validator("service_type")
    @classmethod
    def check_service_type(cls, value: str | None):
        if value is None:
            return None
        
        value = value.strip()
        
        if len(value) < 1 or len(value) > 30:
            raise ValueError("service_type must be 1 to 30 characters")
        return value

    @field_validator("description")
    @classmethod
    def check_description(cls, value: str | None):
        
        if value is None:
            return None
        
        value = value.strip()
        return value or None

    @field_validator("mileage_km")
    @classmethod
    def check_mileage(cls, value: int | None):
        if value is None:
            return None
        
        if value < 0:
            raise ValueError("mileage_km cannot be negative")
        return value

    @field_validator("cost")
    @classmethod
    
    def check_cost(cls, value: Decimal | None):
        if value is None:
            return None
        
        if value < 0:
            raise ValueError("cost cannot be negative")
        return value