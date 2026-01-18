from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from database import get_db
from models import User, Location
from schemas import LocationCreate, LocationResponse, LocationUpdate
from routers.auth import get_current_active_user


router = APIRouter(prefix="/locations", tags=["locations"])


@router.post("/", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
def create_location(
    location: LocationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new location record for the current user."""
    db_location = Location(
        user_id=current_user.id,
        latitude=location.latitude,
        longitude=location.longitude,
        accuracy=location.accuracy,
        altitude=location.altitude,
        heading=location.heading,
        speed=location.speed
    )
    db.add(db_location)
    db.commit()
    db.refresh(db_location)
    return db_location


@router.get("/", response_model=List[LocationResponse])
def get_locations(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get location history for the current user with optional date filtering."""
    query = db.query(Location).filter(Location.user_id == current_user.id)

    if start_date:
        query = query.filter(Location.timestamp >= start_date)
    if end_date:
        query = query.filter(Location.timestamp <= end_date)

    locations = query.order_by(Location.timestamp.desc()).offset(skip).limit(limit).all()
    return locations


@router.get("/latest", response_model=LocationResponse)
def get_latest_location(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get the most recent location for the current user."""
    location = db.query(Location).filter(
        Location.user_id == current_user.id
    ).order_by(Location.timestamp.desc()).first()

    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No location data found"
        )
    return location


@router.get("/{location_id}", response_model=LocationResponse)
def get_location(
    location_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific location by ID."""
    location = db.query(Location).filter(
        Location.id == location_id,
        Location.user_id == current_user.id
    ).first()

    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found"
        )
    return location


@router.put("/{location_id}", response_model=LocationResponse)
def update_location(
    location_id: int,
    location_update: LocationUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a specific location."""
    db_location = db.query(Location).filter(
        Location.id == location_id,
        Location.user_id == current_user.id
    ).first()

    if not db_location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found"
        )

    update_data = location_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_location, field, value)

    db.commit()
    db.refresh(db_location)
    return db_location


@router.delete("/{location_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_location(
    location_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a specific location."""
    db_location = db.query(Location).filter(
        Location.id == location_id,
        Location.user_id == current_user.id
    ).first()

    if not db_location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found"
        )

    db.delete(db_location)
    db.commit()
    return None


@router.get("/user/{user_id}", response_model=List[LocationResponse])
def get_user_locations(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get location history for a specific user (admin feature - currently restricted to own data)."""
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access other users' locations"
        )

    locations = db.query(Location).filter(
        Location.user_id == user_id
    ).order_by(Location.timestamp.desc()).offset(skip).limit(limit).all()

    return locations
