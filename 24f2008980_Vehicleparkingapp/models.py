from flask_login import UserMixin
from datetime import datetime
from ext import db, login_manager

@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))

# ADMIN MODEL
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

# USER MODEL
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(50), default='user')

    bookings = db.relationship('Booking', back_populates='user', lazy=True, cascade="all, delete-orphan")

# PARKING LOT MODEL
class ParkingLot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(100))
    pincode = db.Column(db.String(10), nullable=False)
    price = db.Column(db.Float, nullable=False)  # price per hour
    max_spots = db.Column(db.Integer, nullable=False)

    spots = db.relationship('ParkingSpot', back_populates='lot', lazy=True, cascade="all, delete-orphan")
    bookings = db.relationship('Booking', back_populates='lot', lazy=True, cascade="all, delete-orphan")

# PARKING SPOT MODEL
class ParkingSpot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    spot_number = db.Column(db.String(10), nullable=False)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    status = db.Column(db.String(1), default='A')  # A = Available, O = Occupied

    lot = db.relationship('ParkingLot', back_populates='spots')
    bookings = db.relationship('Booking', back_populates='spot', lazy=True, cascade="all, delete-orphan")

# BOOKING MODEL
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    booking_time = db.Column(db.DateTime, default=datetime.now)
    release_time = db.Column(db.DateTime, nullable=True)

    user = db.relationship("User", back_populates="bookings")
    lot = db.relationship("ParkingLot", back_populates="bookings")
    spot = db.relationship("ParkingSpot", back_populates="bookings")

    def is_active(self):
        return self.release_time is None

    def get_duration_hr_min(self):
        end = self.release_time or datetime.now()
        duration = end - self.booking_time
        total_minutes = int(duration.total_seconds() // 60)
        hours = total_minutes // 60
        minutes = total_minutes % 60
        return f"{hours} hr {minutes} min"

