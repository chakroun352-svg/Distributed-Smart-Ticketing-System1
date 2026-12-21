from datetime import datetime, timedelta
from database import engine, Base, SessionLocal, User, Event, Seat

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

db = SessionLocal()
db.add_all([
    User(email="test@test.com", full_name="Test User"),
    User(email="alice@test.com", full_name="Alice"),
])

events_specs = [
    ("Symphony Night", "Concert", "Parma", 10, 45.0, 60),
    ("Tech Talk",       "Conference", "Milan", 20, 25.0, 40),
]

for name, category, venue, days, price, seats in events_specs:
    ev = Event(
        name=name, category=category, venue=venue,
        date=datetime.utcnow() + timedelta(days=days),
        price=price, total_seats=seats,
    )
    db.add(ev)
    db.commit()
    for i in range(seats):
        row = i // 10
        col = i % 10 + 1
        db.add(Seat(event_id=ev.id, seat_number=f"{chr(65 + row)}{col}"))
    db.commit()

print("✅ Database created with 2 events and 2 users.")