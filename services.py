from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from database import Seat, Event, Booking


class BookingError(Exception):
    pass


def create_booking(db, user_id, event_id, seat_number, idempotency_key=None, node_id="node1"):
    # 1) Idempotence (anti-doublons réseau)
    if idempotency_key:
        existing = db.execute(
            select(Booking).where(Booking.idempotency_key == idempotency_key)
        ).scalar_one_or_none()
        if existing:
            return existing

    
    seat = db.execute(
        select(Seat)
        .where(Seat.event_id == event_id, Seat.seat_number == seat_number)
        .with_for_update()
    ).scalar_one_or_none()

    if not seat or seat.status != "available":
        raise BookingError("Siège indisponible ou déjà réservé.")

    event = db.get(Event, event_id)
    if not event:
        raise BookingError("Événement introuvable.")

    # 3) Vérification applicative supplémentaire (utile pour SQLite)
    already_booked = db.execute(
        select(Booking).where(
            Booking.event_id == event_id,
            Booking.seat_number == seat_number,
        )
    ).scalar_one_or_none()
    if already_booked:
        raise BookingError("Siège déjà réservé.")

    seat.status = "booked"
    booking = Booking(
        user_id=user_id,
        event_id=event_id,
        seat_number=seat_number,
        price=event.price,
        idempotency_key=idempotency_key,
        node_id=node_id,
    )
    db.add(booking)

    try:
        db.commit()
    except IntegrityError:
        
        db.rollback()
        raise BookingError("Siège déjà réservé (concurrence).")

    db.refresh(booking)
    return booking