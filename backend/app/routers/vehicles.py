from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


from app.database import get_db
from app.deps import get_current_user
from app.models import ServiceLog, User, Vehicle
from app.schemas.common import ok
from app.schemas.vehicles import (
    VehicleCreate,
    VehicleUpdate,
    serialize_log,
    serialize_vehicle,
)
from app.security import compute_vin_hmac, encrypt, normalize_vin

router = APIRouter()

def _get_owned_vehicle(db: Session, vehicle_id: int, current_user: User):
    vehicle = db.get(Vehicle, vehicle_id)
    
    if vehicle is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Vehicle not found")
    
    if vehicle.owner_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You do not have access to this vehicle")
    return vehicle


@router.post("/vehicles", status_code=status.HTTP_201_CREATED)
def create_vehicle(
    payload: VehicleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vin = normalize_vin(payload.vin)
    vin_hash = compute_vin_hmac(vin)

    existing = db.query(Vehicle).filter(Vehicle.vin_lookup_hash == vin_hash).first()
    if existing is not None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "A vehicle with this exact VIN is already registered",)

    vehicle = Vehicle(
        owner_id=current_user.id,
        make=payload.make,
        model=payload.model,
        year=payload.year,
        plate_number=payload.plate_number,
        vin_encrypted=encrypt(vin),
        vin_lookup_hash=vin_hash,)
    
    db.add(vehicle)
    
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "A vehicle with this exact VIN is already registered",)
        
    db.refresh(vehicle)
    return ok(serialize_vehicle(vehicle))

@router.get("/vehicles")
def list_my_vehicles(db: Session = Depends(get_db), current_user: User = Depends(get_current_user),):
    
    vehicles = db.query(Vehicle).filter(Vehicle.owner_id == current_user.id).all()

    result = []
    for vehicle in vehicles:
        result.append(serialize_vehicle(vehicle))

    return ok(result)

@router.get("/vehicles/{vehicle_id}")
def get_vehicle(vehicle_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user),):
    vehicle = _get_owned_vehicle(db, vehicle_id, current_user)
    
    return ok(serialize_vehicle(vehicle))

@router.patch("/vehicles/{vehicle_id}")
def update_vehicle(vehicle_id: int, payload: VehicleUpdate,db: Session = Depends(get_db), current_user: User = Depends(get_current_user),):
    
    vehicle = _get_owned_vehicle(db, vehicle_id, current_user)
    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "No fields provided to update")

    for field, value in updates.items():
        
        if value is None:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"{field} cannot be null")
        setattr(vehicle, field, value)

    db.commit()
    db.refresh(vehicle)
    
    return ok(serialize_vehicle(vehicle))

@router.delete("/vehicles/{vehicle_id}")
def delete_vehicle(vehicle_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user),
):
    vehicle = _get_owned_vehicle(db, vehicle_id, current_user)
    db.delete(vehicle)
    
    db.commit()
    return ok({"deleted": True, "id": vehicle_id})


@router.get("/vehicles/{vehicle_id}/logs")
def get_vehicle_logs( vehicle_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user),):
    vehicle = _get_owned_vehicle(db, vehicle_id, current_user)

    query = db.query(ServiceLog)
    query = query.filter(ServiceLog.vehicle_id == vehicle.id)
    
    query = query.order_by(ServiceLog.service_date.desc(), ServiceLog.id.desc())
    logs = query.all()

    result = []
    for log in logs:
        result.append(serialize_log(log))

    return ok(result)