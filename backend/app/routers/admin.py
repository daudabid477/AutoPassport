from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin
from app.models import ServiceLog, User, Vehicle
from app.schemas.common import ok

from app.schemas.logs import LogCreate, LogUpdate
from app.schemas.vehicles import serialize_log, serialize_vehicle
from app.security import compute_vin_hmac

router = APIRouter()

@router.get("/admin/vehicles")
def admin_list_or_search_vehicles(
    vin: str | None = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),):
    
    # Scenario 1: Admin searched for a specific VIN of evhicle
    if vin is not None:
        
        if vin.strip() == "":
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "VIN cannot be empty")

        vin_hash = compute_vin_hmac(vin)

        query = db.query(Vehicle)
        query = query.filter(Vehicle.vin_lookup_hash == vin_hash)
        vehicle = query.first()

        if vehicle is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Vehicle not found")

        return ok(serialize_vehicle(vehicle))

    # Case 2: if no VIN given return all vehicles based on newest first.
    query = db.query(Vehicle)
    query = query.order_by(Vehicle.id.desc())
    vehicles = query.all()

    result = []
    for vehicle in vehicles:
        result.append(serialize_vehicle(vehicle))

    return ok(result)

@router.post("/admin/vehicles/{vehicle_id}/logs", status_code=status.HTTP_201_CREATED)
def admin_create_log(vehicle_id: int,payload: LogCreate,db: Session = Depends(get_db),current_admin: User = Depends(require_admin),):
    
    # Make sure the vehicle exists
    vehicle = db.get(Vehicle, vehicle_id)
    
    if vehicle is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Vehicle not found")

    #  Find the log with the highest mileage for this car
    query = db.query(ServiceLog)
    query = query.filter(ServiceLog.vehicle_id == vehicle.id)
    query = query.order_by(ServiceLog.mileage_km.desc())
    
    highest_log = query.first()

    # Block if the new mileage is lower than the previous highest
    if highest_log is not None:
        
        if payload.mileage_km < highest_log.mileage_km:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"Mileage ({payload.mileage_km} km) cannot be lower than previous recorded mileage ({highest_log.mileage_km} km)",)

    # Step 4: Create and save the new service log
    log = ServiceLog(
        vehicle_id=vehicle.id,
        workshop_admin_id=current_admin.id,
        service_type=payload.service_type,
        description=payload.description,
        mileage_km=payload.mileage_km,
        cost=payload.cost,
        service_date=payload.service_date,
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return ok(serialize_log(log))

@router.patch("/admin/logs/{log_id}")
def admin_update_log(
    log_id: int,
    payload: LogUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
):
    log = db.get(ServiceLog, log_id)
    if log is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Service log not found")

    updates = payload.model_dump(exclude_unset=True)
    
    if not updates:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "No fields provided to update")

    for field, value in updates.items():
        
        if field != "description" and value is None:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"{field} cannot be null")
        setattr(log, field, value)

    db.commit()
    db.refresh(log)
    return ok(serialize_log(log))

@router.delete("/admin/logs/{log_id}")
def admin_delete_log(log_id: int,db: Session = Depends(get_db),current_admin: User = Depends(require_admin),):
    
    log = db.get(ServiceLog, log_id)
    
    if log is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Service log not found")

    db.delete(log)
    db.commit()
    return ok({"deleted": True, "id": log_id})
