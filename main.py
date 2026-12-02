
import os
import uuid
from datetime import date, datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, EmailStr, Field

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    text,
)

from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    relationship,
    Session,
)


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv(Path(__file__).resolve().parent / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from .env")

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Velora Stay Hotel API",
    description="Hotel booking and Gmail confirmation system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# DATABASE MODELS
# ==========================================

class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    capacity = Column(Integer, nullable=False)
    status = Column(String, default="Available")
    image = Column(String, nullable=True)
    amenities = Column(String, nullable=True)

    bookings = relationship(
        "Booking",
        back_populates="room"
    )


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    booking_code = Column(String, unique=True, index=True)

    guest_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String, nullable=False)

    guests = Column(Integer, nullable=False)

    room_id = Column(
        Integer,
        ForeignKey("rooms.id"),
        nullable=False
    )

    check_in = Column(Date, nullable=False)
    check_out = Column(Date, nullable=False)

    nights = Column(Integer, nullable=False)
    total_amount = Column(Integer, nullable=False)

    special_requests = Column(String, nullable=True)

    status = Column(String, default="Confirmed")
    email_sent = Column(String, default="No")

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    room = relationship(
        "Room",
        back_populates="bookings"
    )


# ==========================================
# BOOKING REQUEST MODEL
# ==========================================

class BookingCreate(BaseModel):

    guest_name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    phone: str = Field(min_length=7, max_length=20)

    guests: int = Field(ge=1)

    room_id: int

    check_in: date

    check_out: date

    special_requests: str | None = None


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# ==========================================
# GOOGLE APPS SCRIPT EMAIL FUNCTION
# ==========================================

def send_confirmation_email(booking):

    script_url = os.getenv("GOOGLE_SCRIPT_URL")
    token = os.getenv("EMAIL_WEBHOOK_TOKEN")

    if not script_url or not token:
        raise RuntimeError(
            "Google email settings are missing in .env"
        )

    if not script_url.endswith("/exec"):
        raise RuntimeError(
            "Google Script URL must be the deployed Web App URL ending in /exec"
        )

    if not booking.room:
        raise RuntimeError(
            "Room information is missing for this booking."
        )

    room_details = (
        f"{booking.room.number} - {booking.room.name}"
    )

    payload = {
        "token": token,
        "email": booking.email,
        "guest_name": booking.guest_name,
        "booking_id": booking.booking_code,
        "room": room_details,
        "room_name": booking.room.name,
        "room_number": booking.room.number,
        "total_amount": str(booking.total_amount),
        "check_in": booking.check_in.isoformat(),
        "check_out": booking.check_out.isoformat(),
        "nights": booking.nights,
    }

    response = requests.post(
        script_url,
        json=payload,
        timeout=30,
        allow_redirects=True
    )

    print("\n========== EMAIL DEBUG ==========")
    print("HTTP STATUS:", response.status_code)
    print("FINAL URL:", response.url)
    print(
        "RESPONSE TYPE:",
        response.headers.get("Content-Type")
    )
    print("GOOGLE RESPONSE:", response.text[:1000])
    print("=================================\n")

    if not response.ok:
        raise RuntimeError(
            f"Email API HTTP error: {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

    try:
        result = response.json()

    except ValueError:
        raise RuntimeError(
            "Google Apps Script did not return valid JSON. "
            f"Response: {response.text[:500]}"
        )

    if not isinstance(result, dict):
        raise RuntimeError("Invalid Google email response.")

    if result.get("success") is not True:
        raise RuntimeError(
            result.get("message", "Email sending failed.")
        )

    print(
        "EMAIL SENT SUCCESSFULLY TO:",
        booking.email
    )

    return result


# ==========================================
# CREATE TABLES AND SAMPLE ROOMS
# ==========================================

@app.on_event("startup")
def startup_event():

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:

        if db.query(Room).count() == 0:

            sample_rooms = [

                Room(
                    number="101",
                    name="Deluxe King Room",
                    price=5200,
                    capacity=2,
                    status="Available",
                    image="",
                    amenities="WiFi, AC, TV, King Bed"
                ),

                Room(
                    number="102",
                    name="Executive Suite",
                    price=8900,
                    capacity=3,
                    status="Occupied",
                    image="",
                    amenities="WiFi, AC, TV, Mini Bar"
                ),

                Room(
                    number="103",
                    name="Premium Twin Room",
                    price=4600,
                    capacity=2,
                    status="Available",
                    image="",
                    amenities="WiFi, AC, TV, Twin Beds"
                ),

                Room(
                    number="201",
                    name="Luxury Deluxe Room",
                    price=5600,
                    capacity=2,
                    status="Occupied",
                    image="",
                    amenities="WiFi, AC, TV, Balcony"
                ),

                Room(
                    number="202",
                    name="Presidential Suite",
                    price=15500,
                    capacity=4,
                    status="Maintenance",
                    image="",
                    amenities="WiFi, AC, TV, Living Area"
                ),

                Room(
                    number="203",
                    name="Family Room",
                    price=7200,
                    capacity=4,
                    status="Available",
                    image="",
                    amenities="WiFi, AC, TV, Family Beds"
                )

            ]

            db.add_all(sample_rooms)
            db.commit()

            print("Sample rooms added successfully.")

    finally:
        db.close()


# ==========================================
# HOME API
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to Velora Stay Hotel API",
        "status": "Running"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check(db: Session = Depends(get_db)):

    try:

        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Database connection failed."
        )


# ==========================================
# GET ALL ROOMS
# ==========================================

@app.get("/rooms")
def get_rooms(db: Session = Depends(get_db)):

    rooms = db.query(Room).all()

    return [
        {
            "id": room.id,
            "number": room.number,
            "name": room.name,
            "price": room.price,
            "capacity": room.capacity,
            "status": room.status,
            "image": room.image,
            "amenities": room.amenities
        }
        for room in rooms
    ]


# ==========================================
# GET ALL BOOKINGS
# ==========================================

@app.get("/bookings")
def get_bookings(db: Session = Depends(get_db)):

    bookings = (
        db.query(Booking)
        .order_by(Booking.created_at.desc())
        .all()
    )

    result = []

    for booking in bookings:

        room_details = (
            f"{booking.room.number} - {booking.room.name}"
        )

        result.append({

            "id": booking.id,

            "booking_id": booking.booking_code,
            "booking_code": booking.booking_code,

            "guest_name": booking.guest_name,
            "email": booking.email,
            "phone": booking.phone,

            "guests": booking.guests,

            "room_id": booking.room_id,
            "room": room_details,
            "room_name": booking.room.name,
            "room_number": booking.room.number,

            "check_in": booking.check_in.isoformat(),
            "check_out": booking.check_out.isoformat(),

            "nights": booking.nights,
            "total_amount": booking.total_amount,

            "special_requests": booking.special_requests,

            "status": booking.status,
            "email_sent": booking.email_sent,

            "created_at": (
                booking.created_at.isoformat()
                if booking.created_at else None
            )
        })

    return result


# ==========================================
# CREATE BOOKING
# ==========================================

@app.post("/bookings")
def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db)
):

    # CHECK-IN VALIDATION
    if booking_data.check_in < date.today():

        raise HTTPException(
            status_code=400,
            detail="Check-in date cannot be in the past."
        )

    # CHECK-OUT VALIDATION
    if booking_data.check_out <= booking_data.check_in:

        raise HTTPException(
            status_code=400,
            detail="Check-out must be after check-in."
        )

    # FIND ROOM
    room = (
        db.query(Room)
        .filter(Room.id == booking_data.room_id)
        .first()
    )

    if not room:

        raise HTTPException(
            status_code=404,
            detail="Room not found."
        )

    # MAINTENANCE CHECK
    if room.status == "Maintenance":

        raise HTTPException(
            status_code=400,
            detail="This room is currently under maintenance."
        )

    # CAPACITY CHECK
    if booking_data.guests > room.capacity:

        raise HTTPException(
            status_code=400,
            detail=f"This room allows maximum {room.capacity} guests."
        )

    # DATE AVAILABILITY CHECK
    overlapping_booking = (
        db.query(Booking)
        .filter(
            Booking.room_id == room.id,
            Booking.status == "Confirmed",
            Booking.check_in < booking_data.check_out,
            Booking.check_out > booking_data.check_in
        )
        .first()
    )

    if overlapping_booking:

        raise HTTPException(
            status_code=409,
            detail="This room is already booked for these dates."
        )

    # CALCULATE PRICE
    nights = (
        booking_data.check_out - booking_data.check_in
    ).days

    total_amount = room.price * nights

    # BOOKING CODE
    booking_code = (
        "VLS-" + uuid.uuid4().hex[:8].upper()
    )

    # CREATE BOOKING
    new_booking = Booking(

        booking_code=booking_code,

        guest_name=booking_data.guest_name,

        email=str(booking_data.email),

        phone=booking_data.phone,

        guests=booking_data.guests,

        room_id=room.id,

        check_in=booking_data.check_in,

        check_out=booking_data.check_out,

        nights=nights,

        total_amount=total_amount,

        special_requests=booking_data.special_requests,

        status="Confirmed",

        email_sent="No"
    )

    # SAVE TO DATABASE FIRST
    try:

        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not save booking in database."
        )

    # SEND GMAIL CONFIRMATION
    email_error = None

    try:

        send_confirmation_email(new_booking)

        new_booking.email_sent = "Yes"

        db.commit()
        db.refresh(new_booking)

    except Exception as error:

        email_error = str(error)

        print("EMAIL ERROR:", email_error)

        new_booking.email_sent = "No"

        db.commit()

    # ==========================================
    # PREPARE COMPATIBLE RESPONSE
    # ==========================================

    room_details = f"{room.number} - {room.name}"

    booking_details = {

        "id": new_booking.id,

        "booking_id": new_booking.booking_code,
        "booking_code": new_booking.booking_code,

        "guest_name": new_booking.guest_name,
        "email": new_booking.email,
        "phone": new_booking.phone,

        "guests": new_booking.guests,

        "room_id": new_booking.room_id,
        "room": room_details,
        "room_name": room.name,
        "room_number": room.number,

        "check_in": new_booking.check_in.isoformat(),
        "check_out": new_booking.check_out.isoformat(),

        "nights": new_booking.nights,
        "total_amount": new_booking.total_amount,

        "status": new_booking.status,
        "email_sent": new_booking.email_sent,

        "special_requests": new_booking.special_requests
    }

    # ==========================================
    # FINAL RESPONSE
    # ==========================================

    return {

        "success": True,

        "message": (
            "Booking confirmed and email sent successfully."
            if not email_error
            else "Booking saved, but email could not be sent."
        ),

        # TOP-LEVEL COMPATIBILITY FIELDS
        **booking_details,

        # NESTED COMPATIBILITY FIELDS
        "booking": booking_details,

        "email_error": email_error
    }
