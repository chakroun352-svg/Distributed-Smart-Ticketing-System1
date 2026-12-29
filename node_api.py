import os
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import BaseModel

from database import SessionLocal, Event, Seat, Booking
from services import create_booking, BookingError

NODE_ID = os.getenv("NODE_ID", "node1")


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="Smart Ticketing Node", lifespan=lifespan)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class BookReq(BaseModel):
    user_id: int
    event_id: int
    seat_number: str


class EventReq(BaseModel):
    name: str
    category: str
    venue: str
    date: datetime
    price: float
    total_seats: int


@app.get("/health")
def health():
    return {"status": "healthy", "node_id": NODE_ID}


@app.get("/events/")
def list_events(db: Session = Depends(get_db)):
    events = db.execute(select(Event)).scalars().all()
    result = []
    for event in events:
        seats = db.execute(select(Seat).where(Seat.event_id == event.id)).scalars().all()
        available = sum(1 for seat in seats if seat.status == "available")
        result.append({
            "id": event.id,
            "name": event.name,
            "price": event.price,
            "venue": event.venue,
            "category": event.category,
            "date": event.date.isoformat(),
            "seats_total": event.total_seats,
            "seats_available": available,
        })
    return result


@app.get("/seats/event/{event_id}")
def list_seats(event_id: int, db: Session = Depends(get_db)):
    seats = db.execute(select(Seat).where(Seat.event_id == event_id)).scalars().all()
    return [{"seat_number": s.seat_number, "status": s.status} for s in seats]


@app.get("/bookings/")
def list_bookings(db: Session = Depends(get_db)):
    bookings = db.execute(select(Booking)).scalars().all()
    return [
        {
            "id": b.id,
            "user_id": b.user_id,
            "event_id": b.event_id,
            "seat": b.seat_number,
            "status": b.status,
            "price": b.price,
            "node": b.node_id,
            "idempotency_key": b.idempotency_key,
            "created_at": b.created_at.isoformat() if b.created_at else None,
        }
        for b in bookings
    ]


@app.get("/bookings/{booking_id}")
def get_booking(booking_id: int, db: Session = Depends(get_db)):
    b = db.get(Booking, booking_id)
    if not b:
        raise HTTPException(404, "Booking not found")
    return {
        "id": b.id,
        "user_id": b.user_id,
        "event_id": b.event_id,
        "seat": b.seat_number,
        "status": b.status,
        "node": b.node_id,
    }


@app.post("/bookings/")
def book(
    req: BookReq,
    idempotency_key: str = Header(None, alias="Idempotency-Key"),
    db: Session = Depends(get_db),
):
    try:
        b = create_booking(
            db, req.user_id, req.event_id, req.seat_number,
            idempotency_key, NODE_ID,
        )
        return {"id": b.id, "seat": b.seat_number, "node": b.node_id}
    except BookingError as e:
        raise HTTPException(409, str(e))


def _generate_seat_names(existing_count: int, target_count: int):
    """Génère les noms des sièges manquants sans collision."""
    names = []
    for index in range(existing_count, target_count):
        row_index = index // 10
        column = index % 10 + 1
        names.append(f"{chr(65 + row_index)}{column}")
    return names


@app.post("/events/", status_code=201)
def create_event(req: EventReq, db: Session = Depends(get_db)):
    if req.total_seats < 1:
        raise HTTPException(400, "total_seats must be positive")

    event = Event(
        name=req.name,
        category=req.category,
        venue=req.venue,
        date=req.date,
        price=req.price,
        total_seats=req.total_seats,
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    for seat_name in _generate_seat_names(0, req.total_seats):
        db.add(Seat(event_id=event.id, seat_number=seat_name))
    db.commit()
    return {"id": event.id, "name": event.name}


@app.put("/events/{event_id}")
def update_event(event_id: int, req: EventReq, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(404, "Event not found")
    if req.total_seats < 1:
        raise HTTPException(400, "total_seats must be positive")

    event.name = req.name
    event.category = req.category
    event.venue = req.venue
    event.date = req.date
    event.price = req.price
    event.total_seats = req.total_seats

    
    existing = (
        db.execute(select(Seat).where(Seat.event_id == event_id).order_by(Seat.id))
        .scalars()
        .all()
    )

    if len(existing) < req.total_seats:
        
        max_row, max_col = -1, 0
        for s in existing:
            row = ord(s.seat_number[0]) - ord("A")
            col = int(s.seat_number[1:])
            if (row, col) > (max_row, max_col):
                max_row, max_col = row, col
        next_index = max_row * 10 + max_col + 1
        for index in range(next_index, next_index + (req.total_seats - len(existing))):
            row_index = index // 10
            column = index % 10 + 1
            db.add(Seat(event_id=event_id, seat_number=f"{chr(65 + row_index)}{column}"))
    elif len(existing) > req.total_seats:
        for seat in existing[req.total_seats:]:
            if seat.status == "available":
                db.delete(seat)

    db.commit()
    db.refresh(event)
    return {"id": event.id, "name": event.name}