# Name : PONNAM SRI SAI
# Created on : 2025
# Time : 12:00 PM
# Purpose : SQLAlchemy database models for VEPASY (Vehicle Parking System)

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class User(db.Model, UserMixin):
    """User model for registered customers who can book parking spots."""
    
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_email = db.Column(db.String(100), nullable=False, unique=True)
    hash_password = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(50), nullable=False)
    address = db.Column(db.Text, nullable=False)
    pin_code = db.Column(db.Integer, nullable=False)
    vehicle_no = db.Column(db.String(20), nullable=False)
    active = db.Column(db.Boolean, default=True)
    
    # Relationships
    bookings = db.relationship('Booking', backref='booked_user', lazy=True)
    
    @property
    def user_id(self):
        """Generate unique user ID."""
        return f"VU{self.id:05d}"
    
    def __repr__(self):
        return f"{self.user_id}"


class Admin(db.Model, UserMixin):
    """Admin model for system administrators."""
    
    __tablename__ = 'admin'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    admin_email = db.Column(db.String(100), nullable=False, unique=True)
    hash_password = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(50), nullable=False)
    address = db.Column(db.Text, nullable=False)
    pin_code = db.Column(db.Integer, nullable=False)
    
    @property
    def admin_id(self):
        """Generate unique admin ID."""
        return f"VA{self.id:03d}"
    
    def __repr__(self):
        return f"{self.admin_id}"


class ParkingLot(db.Model):
    """Parking Lot model representing a parking facility."""
    
    __tablename__ = 'parking_lot'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    occupancy_data = db.Column(db.Integer, default=0)
    max_spots = db.Column(db.Integer, nullable=False)
    price_per_hour = db.Column(db.Integer, nullable=False)
    prime_location = db.Column(db.String(100), nullable=False)
    pin_code = db.Column(db.Integer, nullable=False)
    address = db.Column(db.Text, nullable=False)
    
    # Relationships
    parking_spots = db.relationship('ParkingSpot', back_populates='parking_lot', lazy=True)
    
    @property
    def lot_id(self):
        """Generate unique lot ID."""
        return f"VL{self.id:04d}"
    
    def __repr__(self):
        return f"{self.lot_id}"
    
    @property
    def available_spots(self):
        """Calculate available parking spots."""
        return self.max_spots - self.occupancy_data


class ParkingSpot(db.Model):
    """Parking Spot model representing individual spots within a parking lot."""
    
    __tablename__ = 'parking_spot'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    status = db.Column(db.Integer, nullable=False, default=1)  # 1 = available, 0 = occupied
    
    # Relationships
    parking_lot = db.relationship('ParkingLot', back_populates='parking_spots', lazy=True)
    bookings = db.relationship('Booking', backref='booked_spot', lazy=True)
    
    @property
    def spot_id(self):
        """Generate unique spot ID."""
        return f"VS{self.id:06d}"
    
    def __repr__(self):
        return f"{self.spot_id}"


class Booking(db.Model):
    """Booking model representing a parking reservation."""
    
    __tablename__ = 'bookings'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    vehicle_no = db.Column(db.String(20), nullable=False)
    boarding_time = db.Column(db.DateTime())
    leaving_time = db.Column(db.DateTime)
    total_price = db.Column(db.Integer)
    
    # Relationships
    parking_spot = db.relationship('ParkingSpot', back_populates='bookings', lazy=True)
    user = db.relationship('User', back_populates='bookings', lazy=True)
    
    @property
    def booking_id(self):
        """Generate unique booking ID."""
        return f"VB{self.id:08d}"
    
    def __repr__(self):
        return f"{self.booking_id}"

