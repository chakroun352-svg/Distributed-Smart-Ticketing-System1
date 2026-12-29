import httpx
import streamlit as st

LB_URL = "http://localhost:8081"


@st.cache_data(ttl=2)
def fetch_events():
    try:
        r = httpx.get(f"{LB_URL}/events/", timeout=3.0)
        return r.json() if r.status_code == 200 else []
    except:
        return []


@st.cache_data(ttl=2)
def fetch_seats(event_id: int):
    try:
        r = httpx.get(f"{LB_URL}/seats/event/{event_id}", timeout=3.0)
        return r.json() if r.status_code == 200 else []
    except:
        return []



def fetch_cluster_status():
    try:
        r = httpx.get(f"{LB_URL}/lb/status", timeout=3.0)
        return r.json() if r.status_code == 200 else {"nodes": []}
    except:
        return {"nodes": []}


def fetch_bookings():
    try:
        r = httpx.get(f"{LB_URL}/bookings/", timeout=3.0)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []


def create_booking(user_id: int, event_id: int, seat_number: str):
    try:
        r = httpx.post(
            f"{LB_URL}/bookings/",
            json={"user_id": user_id, "event_id": event_id, "seat_number": seat_number},
            timeout=5.0,
        )
        return r.status_code, r.json()
    except Exception as exc:
        return 503, {"detail": str(exc)}


def set_strategy(strategy: str):
    try:
        r = httpx.post(f"{LB_URL}/lb/strategy/{strategy}", timeout=3.0)
        return r.status_code == 200, r.json()
    except Exception as exc:
        return False, {"detail": str(exc)}


def simulate_failure(node_name: str, recover: bool = False):
    action = "recover" if recover else "simulate-failure"
    try:
        r = httpx.post(f"{LB_URL}/lb/{action}/{node_name}", timeout=3.0)
        return r.status_code == 200, r.json()
    except Exception as exc:
        return False, {"detail": str(exc)}


def create_event(payload):
    try:
        r = httpx.post(f"{LB_URL}/events/", json=payload, timeout=5.0)
        return r.status_code, r.json()
    except Exception as exc:
        return 503, {"detail": str(exc)}


def update_event(event_id: int, payload):
    try:
        r = httpx.put(f"{LB_URL}/events/{event_id}", json=payload, timeout=5.0)
        return r.status_code, r.json()
    except Exception as exc:
        return 503, {"detail": str(exc)}