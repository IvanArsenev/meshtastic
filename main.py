from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy import select, func, or_
from fastapi.middleware.cors import CORSMiddleware
import uuid
import uvicorn
from models import *
from config import API_HOST, API_PORT


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    """
    Dependency that provides a SQLAlchemy database session.
    It yields a session and ensures proper cleanup after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/register/")
async def register(user_data: NodaCreate, db: Session = Depends(get_db)):
    """
    Register a new Noda record in the database.

    Validates that 'noda_fullname', 'noda_shortname', and 'noda_id' (if provided)
    are unique before creating the record.

    Args:
        user_data (NodaCreate): Input data for the new Noda.
        db (Session): Active database session.

    Returns:
        dict: Confirmation message.
    """
    existing = db.execute(
        select(Noda).where(
            or_(
                Noda.noda_fullname == user_data.noda_fullname,
                Noda.noda_shortname == user_data.noda_shortname,
                Noda.noda_id == user_data.noda_id,
            )
        )
    ).scalar_one_or_none()

    if existing:
        raise HTTPException(status_code=400, detail="Noda with these parameters already exists")

    db_noda = Noda(
        id=str(uuid.uuid4()),
        telegram_id=user_data.telegram_id,
        noda_id=user_data.noda_id,
        noda_fullname=user_data.noda_fullname,
        noda_shortname=user_data.noda_shortname,
        geo=user_data.geo,
        registration_date=func.now(),
    )
    db.add(db_noda)
    db.commit()
    db.refresh(db_noda)

    return {"detail": "Noda created successfully"}


@app.put("/update/")
async def update_noda(data: NodaUpdate, db: Session = Depends(get_db)):
    """
    Update an existing Noda record.

    Ensures that updated values for 'noda_fullname', 'noda_shortname', and 'noda_id'
    remain unique across all records.

    Args:
        data (NodaUpdate): Data to update.
        db (Session): Active database session.

    Returns:
        dict: Confirmation message and updated Noda data.
    """
    db_noda = db.execute(select(Noda).where(Noda.id == data.id)).scalar_one_or_none()
    if not db_noda:
        raise HTTPException(status_code=404, detail="Noda not found")

    existing = db.execute(
        select(Noda).where(
            or_(
                Noda.noda_fullname == data.noda_fullname,
                Noda.noda_shortname == data.noda_shortname,
                Noda.noda_id == data.noda_id,
            ),
            Noda.id != data.id
        )
    ).scalar_one_or_none()

    if existing:
        raise HTTPException(status_code=400, detail="Another Noda with these parameters already exists")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(db_noda, field, value)

    db.commit()
    db.refresh(db_noda)

    return {"detail": "Data updated successfully", "noda": db_noda}


@app.delete("/delete/")
async def delete_noda(data: NodaDelete, db: Session = Depends(get_db)):
    """
    Delete a Noda record by its ID.

    Args:
        data (NodaDelete): Object containing the Noda ID to delete.
        db (Session): Active database session.

    Returns:
        dict: Confirmation message.
    """
    db_noda = db.execute(select(Noda).where(Noda.id == data.id)).scalar_one_or_none()
    if not db_noda:
        raise HTTPException(status_code=404, detail="Noda not found")

    db.delete(db_noda)
    db.commit()

    return {"detail": "Noda deleted successfully"}


@app.get("/nodas/")
async def get_nodas(db: Session = Depends(get_db)):
    """
    Retrieve all Noda records from the database.

    Args:
        db (Session): Active database session.

    Returns:
        list[dict]: List of all Noda objects.
    """
    nodas = db.execute(select(Noda)).scalars().all()
    return nodas


if __name__ == "__main__":
    uvicorn.run(app, host=API_HOST, port=API_PORT)
