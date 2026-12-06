import re
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.models import ServiceLog, Vehicle
from app.security import decrypt, normalize_vin

def _validate_vin(value: str):
    vin = normalize_vin(value)
    if len(vin) != 17 or not vin.isascii() or not vin.isalnum() or any(c in "IOQ" for c in vin):
        raise ValueError("VIN must be 17 alphanumeric chars with no I, O, or Q")
    return vin

def _validate_year_value(value: int):
    
    max_year = datetime.now().year + 1
    
    if not (1950 <= value <= max_year):
        raise ValueError(f"year must be between 1950 and {max_year}")
    
    return value

def _strip_non_empty(value: str):
    
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("cannot be empty or whitespace")
    return cleaned

class VehicleCreate(BaseModel):
    
    make: str = Field(..., min_length=1, max_length=50)
    model: str = Field(..., min_length=1, max_length=50)
    year: int
    plate_number: str = Field(..., min_length=1, max_length=20)
    vin: str

    @field_validator("make", "model", "plate_number")
    @classmethod
    
    def clean_text_fields(cls, value: str):
        return _strip_non_empty(value)
    
    @field_validator("year")
    @classmethod
    def check_year(cls, value: int):
        return _validate_year_value(value)

    @field_validator("vin")
    @classmethod
    def check_vin(cls, value: str):
        vin = normalize_vin(value)
        
        if not VIN_PATTERN.match(vin):
            raise ValueError("VIN must be exactly 17 alphanumeric characters and cannot contain I, O, or Q")
            
        return vin
    
class VehicleUpdate(BaseModel):
    make: str | None = Field(default=None, min_length=1, max_length=50)
    model: str | None = Field(default=None, min_length=1, max_length=50)
    
    year: int | None = None
    plate_number: str | None = Field(default=None, min_length=1, max_length=20)

    @field_validator("make", "model", "plate_number")
    @classmethod
    
    def clean_optional_text(cls, value: str | None):
        if value is None:
            return None
        return _strip_non_empty(value)

    @field_validator("year")
    @classmethod
    
    def check_optional_year(cls, value: int | None):
        if value is None:
            return None
        return _validate_year_value(value)
    
def serialize_vehicle(vehicle: Vehicle):
    return {
        "id": vehicle.id,
        "owner_id": vehicle.owner_id,
        "make": vehicle.make,
        "model": vehicle.model,
        "year": vehicle.year,
        "plate_number": vehicle.plate_number,
        "vin": decrypt(vehicle.vin_encrypted),
        "created_at": vehicle.created_at.isoformat() if vehicle.created_at else None,
    }

def serialize_log(log: ServiceLog):
    
    return {
        "id": log.id,
        "vehicle_id": log.vehicle_id,
        "workshop_admin_id": log.workshop_admin_id,
        "service_type": log.service_type,
        "description": log.description,
        "mileage_km": log.mileage_km,
        "cost": float(log.cost),
        "service_date": log.service_date.isoformat(),
        "created_at": log.created_at.isoformat() if log.created_at else None,
    }
