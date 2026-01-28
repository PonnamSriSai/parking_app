# Name : PONNAM SRI SAI
# Created on : 2025
# Time : 12:00 PM
# Purpose : Main Flask application file containing all routes for VEPASY (Vehicle Parking System)

from flask import Flask, session, abort, render_template, request, redirect, url_for, flash, get_flashed_messages
from flask_login import LoginManager, login_user, login_required, current_user, logout_user
from flask_bcrypt import Bcrypt
from flask_restful import Api
from datetime import datetime
import os

from models.models import db, User, Admin, ParkingLot, ParkingSpot, Booking
from controllers.forms import (
    UserSignupForm, UserLoginForm, AdminLoginForm, 
    AddParkingLotForm, UserBookingForm, UserReleaseForm, 
    EditAdminProfileForm, EditUserProfileForm
)

# Application configuration
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.sqlite3'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Initialize extensions
app_bcrypt = Bcrypt(app)
api = Api(app)

# Initialize database
db.init_app(app)
app.app_context().push()

# Configure login manager
login_manager = LoginManager(app)
login_manager.login_view = "user_login"

@login_manager.user_loader
def load_user(user_id):
    """Load user based on session role."""
    role = session.get("role")
    if role == "admin":
        return Admin.query.get(int(user_id))
    elif role == "user":
        return User.query.get(int(user_id))
    return None

def is_right_person(role):
    """Check if current user has the required role."""
    if session.get("role") != role:
        abort(403)

# Error handlers
@app.errorhandler(403)
def error_403(error):
    """Handle 403 Forbidden error."""
    return render_template("error_403.html")

# =============================================================================
# PUBLIC ROUTES
# =============================================================================

@app.route("/")
def index():
    """Home page showing all parking lots."""
    lots = ParkingLot.query.all()
    return render_template("index.html", lots=lots)

# =============================================================================
# USER AUTHENTICATION ROUTES
# =============================================================================

@app.route('/user/signup', methods=["GET", "POST"])
def signup():
    """User signup page."""
    form = UserSignupForm()
    if form.validate_on_submit():
        new_user = User(
            user_email=form.email.data,
            hash_password=app_bcrypt.generate_password_hash(form.password.data).decode('utf-8'),
            full_name=form.full_name.data,
            pin_code=form.pin_code.data,
            address=form.address.data,
            vehicle_no=form.vehicle_number.data
        )
        db.session.add(new_user)
        db.session.commit()
        flash("Your account is created successfully. Please login with your credentials.", category='success')
        return redirect(url_for('user_login'))
    
    if form.errors:
        for error_msg in form.errors.values():
            flash(f"Error: {error_msg}", category='danger')
    return render_template("signup.html", form=form)

@app.route('/user/login', methods=["GET", "POST"])
def user_login():
    """User login page."""
    form = UserLoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(user_email=form.email.data).first()
        if user and app_bcrypt.check_password_hash(user.hash_password, form.password.data):
            if not user.active:
                flash("Your account is blocked. Please contact the admin.", category='danger')
                return redirect(url_for('user_login'))
            login_user(user)
            session["role"] = "user"
            flash("Login successfully.", category="success")
            return redirect(url_for('user_dashboard'))
        flash("Incorrect password.", category="danger")
    
    if form.errors:
        for error_msg in form.errors.values():
            flash(f"Error: {error_msg}", category='danger')
    flash("Please login with your credentials.", category='primary')
    return render_template("login.html", form=form)

# =============================================================================
# USER DASHBOARD ROUTES
# =============================================================================

@app.route('/user/dashboard')
@login_required
def user_dashboard():
    """User dashboard showing their bookings."""
    is_right_person('user')
    lots = ParkingLot.query.all()
    bookings = sorted(
        current_user.bookings, 
        key=lambda x: x.leaving_time if x.leaving_time else datetime.max, 
        reverse=True
    )
    return render_template("user_dashboard.html", user=current_user, lots=lots, bookings=bookings)

@app.route('/user/book/<int:lot_id>', methods=["GET", "POST"])
@login_required
def user_book(lot_id):
    """Book a parking spot in a lot."""
    is_right_person('user')
    form = UserBookingForm()
    lot = ParkingLot.query.get_or_404(lot_id)
    spot = ParkingSpot.query.filter_by(lot_id=lot_id, status=1).first()
    
    if form.validate_on_submit():
        booking = Booking(
            boarding_time=form.boarding_time.data,
            spot_id=spot.id,
            user_id=current_user.id,
            vehicle_no=form.vehicle_number.data
        )
        db.session.add(booking)
        lot.occupancy_data += 1
        spot.status = 0
        db.session.commit()
        flash(f"Parking Spot booked successfully at {lot.name}.", category='success')
        return redirect(url_for('user_dashboard'))
    
    if form.errors:
        for error_msg in form.errors.values():
            flash(f"Error: {error_msg}", category='danger')
    return render_template('user_book.html', user=current_user, lot=lot, form=form, spot=spot)

@app.route('/user/release/<int:booking_id>', methods=["GET", "POST"])
@login_required
def user_release(booking_id):
    """Release a booked parking spot."""
    is_right_person('user')
    form = UserReleaseForm()
    booking = Booking.query.get_or_404(booking_id)
    
    if form.leaving_time.data and booking.boarding_time:
        parking_hours = (form.leaving_time.data - booking.boarding_time).total_seconds()
        form.total_hours.data = int(parking_hours // 3600) + 1 if parking_hours % 3600 > 600 else 0
        form.total_price.data = form.total_hours.data * booking.parking_spot.parking_lot.price_per_hour
    
    if form.validate_on_submit():
        booking.leaving_time = form.leaving_time.data
        booking.total_price = form.total_price.data
        booking.parking_spot.status = 1
        booking.parking_spot.parking_lot.occupancy_data -= 1
        db.session.commit()
        flash("Parking Spot Released Successfully.", category="success")
        return redirect(url_for('user_dashboard'))
    
    if form.errors:
        for error_msg in form.errors.values():
            flash(f"Error: {error_msg}", category='danger')
    return render_template('user_release.html', user=current_user, form=form, booking=booking)

@app.route('/user/summary')
@login_required
def user_summary():
    """User summary page with parking statistics."""
    is_right_person('user')
    user_bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.boarding_time.asc()).all()
    
    booking_dates = []
    parking_durations = []
    parking_costs = []
    lot_cost_map = {}
    lot_count_map = {}
    
    for booking in user_bookings:
        if booking.boarding_time and booking.leaving_time:
            duration_hours = (booking.leaving_time - booking.boarding_time).total_seconds() / 3600
            booking_dates.append(booking.boarding_time.strftime('%Y-%m-%d'))
            parking_durations.append(round(duration_hours, 2))
            parking_costs.append(booking.total_price or 0)
            
            lot_name = booking.booked_spot.parking_lot.name
            lot_cost_map[lot_name] = lot_cost_map.get(lot_name, 0) + (booking.total_price or 0)
            lot_count_map[lot_name] = lot_count_map.get(lot_name, 0) + 1
    
    return render_template(
        "user_summary.html",
        user=current_user,
        booking_dates=booking_dates,
        parking_durations=parking_durations,
        parking_costs=parking_costs,
        lot_cost_map=lot_cost_map,
        lot_count_map=lot_count_map
    )

@app.route('/user/edit_profile', methods=["GET", "POST"])
@login_required
def edit_user_profile():
    """Edit user profile."""
    is_right_person('user')
    form = EditUserProfileForm()
    form.address.data = current_user.address
    
    if form.validate_on_submit():
        current_user.full_name = form.full_name.data
        current_user.vehicle_no = form.vehicle_number.data
        current_user.pin_code = form.pin_code.data
        current_user.address = form.address.data
        db.session.commit()
        flash("Profile updated successfully!", category="success")
        return redirect(url_for('user_dashboard'))
    return render_template("edit_profile.html", form=form, user=current_user, edit_user=True)

# =============================================================================
# ADMIN ROUTES
# =============================================================================

@app.route('/admin/login', methods=["GET", "POST"])
def admin_login():
    """Admin login page."""
    form = AdminLoginForm()
    if form.validate_on_submit():
        admin = Admin.query.filter_by(admin_email=form.email.data).first()
        if admin and admin.hash_password == form.password.data:
            login_user(admin)
            session["role"] = "admin"
            flash("Logged in successfully.", category="success")
            return redirect(url_for('admin_dashboard'))
        flash("Incorrect password. Please enter the correct password.", category="danger")
    
    if form.errors:
        for error_msg in form.errors.values():
            flash(f"Error: {error_msg}", category='danger')
    flash("Please login with your credentials.", category='primary')
    return render_template("login.html", form=form, admin_logging=True)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard showing all parking lots."""
    is_right_person('admin')
    lots = ParkingLot.query.all()
    return render_template("admin_dashboard.html", admin=current_user, lots=lots)

@app.route('/admin/edit_profile', methods=["GET", "POST"])
@login_required
def edit_admin_profile():
    """Edit admin profile."""
    is_right_person('admin')
    form = EditAdminProfileForm()
    form.address.data = current_user.address
    
    if form.validate_on_submit():
        current_user.full_name = form.full_name.data
        current_user.pin_code = form.pin_code.data
        current_user.address = form.address.data
        db.session.commit()
        flash("Profile updated successfully!", category="success")
        return redirect(url_for('admin_dashboard'))
    return render_template("edit_profile.html", form=form, admin=current_user)

@app.route('/admin/add/parkinglot', methods=["GET", "POST"])
@login_required
def add_parking_lot():
    """Add a new parking lot."""
    is_right_person('admin')
    form = AddParkingLotForm()
    
    if form.validate_on_submit():
        parking_lot = ParkingLot(
            name=form.lot_name.data,
            max_spots=form.max_spots.data,
            price_per_hour=form.price.data,
            prime_location=form.prime_location.data,
            pin_code=form.pin_code.data,
            address=form.address.data,
            occupancy_data=0
        )
        db.session.add(parking_lot)
        db.session.commit()
        
        # Create parking spots for the lot
        parking_spots = [ParkingSpot(lot_id=parking_lot.id) for _ in range(parking_lot.max_spots)]
        db.session.add_all(parking_spots)
        db.session.commit()
        
        flash("Parking Lot created successfully.", category='success')
        return redirect(url_for('admin_dashboard'))
    
    if form.errors:
        for error_msg in form.errors.values():
            flash(f"Error: {error_msg}", category='danger')
    return render_template("add_parking_lot.html", admin=current_user, form=form)

@app.route('/admin/edit/parkinglot/<int:lot_id>', methods=["GET", "POST"])
@login_required
def edit_parking_lot(lot_id):
    """Edit an existing parking lot."""
    is_right_person('admin')
    form = AddParkingLotForm()
    lot = ParkingLot.query.get_or_404(lot_id)
    form.address.data = lot.address
    form.submit.label.text = "Update"
    
    if form.validate_on_submit():
        lot.name = form.lot_name.data
        spot_difference = lot.max_spots - form.max_spots.data
        
        if spot_difference > 0:
            spots = ParkingSpot.query.filter_by(lot_id=lot.id, status=1).order_by(
                ParkingSpot.id.desc()
            ).limit(abs(spot_difference))
            for spot in spots:
                db.session.delete(spot)
            db.session.commit()
        elif spot_difference < 0:
            new_spots = [ParkingSpot(lot_id=lot.id) for _ in range(abs(spot_difference))]
            db.session.add_all(new_spots)
            db.session.commit()
        
        lot.max_spots = form.max_spots.data
        lot.price_per_hour = form.price.data
        lot.prime_location = form.prime_location.data
        lot.pin_code = form.pin_code.data
        lot.address = form.address.data
        db.session.commit()
        
        flash("Parking Lot updated successfully.", category='success')
        return redirect(url_for('admin_dashboard'))
    
    if form.errors:
        for error_msg in form.errors.values():
            flash(f"Error: {error_msg}", category='danger')
    return render_template("add_parking_lot.html", admin=current_user, form=form, lot=lot)

@app.route('/admin/delete/parkinglot/<int:lot_id>', methods=["GET"])
@login_required
def delete_parking_lot(lot_id):
    """Delete a parking lot."""
    is_right_person('admin')
    ParkingSpot.query.filter_by(lot_id=lot_id).delete()
    db.session.commit()
    flash(f"Parking Lot is deleted.", category="danger")
    ParkingLot.query.filter_by(id=lot_id).delete()
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/parkingspot/<int:spot_id>', methods=["GET", "POST"])
@login_required
def update_parking_spot(spot_id):
    """View parking spot details."""
    is_right_person('admin')
    spot = ParkingSpot.query.get_or_404(spot_id)
    esti_cost = 0
    if spot.bookings:
        last_booking = spot.bookings[-1]
        if last_booking.boarding_time:
            hours = (datetime.now() - last_booking.boarding_time).total_seconds() / 3600
            esti_cost = int(hours) * spot.parking_lot.price_per_hour
    return render_template('admin_parking_spot.html', admin=current_user, spot=spot, esti_cost=esti_cost)

@app.route('/admin/delete/parkingspot/<int:spot_id>/<int:lot_id>', methods=["GET", "POST"])
@login_required
def delete_parking_spot(spot_id, lot_id):
    """Delete a parking spot."""
    is_right_person('admin')
    spot = ParkingSpot.query.filter_by(id=spot_id).first()
    if spot:
        spot.parking_lot.max_spots -= 1
        db.session.delete(spot)
        db.session.commit()
        flash("Parking Spot deleted successfully.", category="info")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/users')
@login_required
def admin_users():
    """View all registered users."""
    is_right_person('admin')
    users = User.query.all()
    return render_template("admin_users.html", admin=current_user, users=users)

@app.route('/admin/toggle_user/<int:user_id>')
@login_required
def admin_toggle_user(user_id):
    """Block or unblock a user."""
    is_right_person('admin')
    user = User.query.get_or_404(user_id)
    user.active = not user.active
    db.session.commit()
    status = "blocked" if not user.active else "unblocked"
    flash(f"User {user.user_id} has been {status}.", "info")
    return redirect(url_for('admin_users'))

@app.route('/admin/search')
@login_required
def admin_search():
    """Admin search page (placeholder)."""
    is_right_person('admin')
    return render_template("admin_search.html", admin=current_user)

@app.route('/admin/summary')
@login_required
def admin_summary():
    """Admin summary page with charts and statistics."""
    is_right_person('admin')
    lots = ParkingLot.query.all()
    
    occupancy_data = {
        'labels': [],
        'occupied': [],
        'available': []
    }
    total_occupied = 0
    total_available = 0
    revenue_data = {
        'labels': [],
        'revenue': []
    }
    
    for lot in lots:
        occupancy_data['labels'].append(lot.name)
        occupied = sum(1 for spot in lot.parking_spots if spot.status == 0)
        available = sum(1 for spot in lot.parking_spots if spot.status == 1)
        
        occupancy_data['occupied'].append(occupied)
        occupancy_data['available'].append(available)
        
        total_occupied += occupied
        total_available += available
        
        total_revenue = sum(
            booking.total_price or 0
            for spot in lot.parking_spots
            for booking in spot.bookings
        )
        revenue_data['labels'].append(lot.name)
        revenue_data['revenue'].append(total_revenue)
    
    return render_template(
        "admin_summary.html",
        admin=current_user,
        occupancy_data=occupancy_data,
        total_occupied=total_occupied,
        total_available=total_available,
        revenue_data=revenue_data,
        parking_lots=lots
    )

@app.route('/logout')
@login_required
def logout():
    """Logout user and clear session."""
    session.pop("role", None)
    logout_user()
    flash("You have been logged out.", category="primary")
    return redirect(url_for('index'))

# Database initialization flag
create_db = True

@app.before_request
def create_db_and_add_admin():
    """Initialize database and create default admin if not exists."""
    global create_db
    if create_db:
        db.create_all()
        create_db = False
        
        if not Admin.query.filter_by(admin_email='admin@vepasy.com').first():
            admin = Admin(
                admin_email='admin@vepasy.com',
                hash_password='q',  # Change in production!
                full_name='Admin',
                address='System Address',
                pin_code=999999
            )
            db.session.add(admin)
            db.session.commit()

if __name__ == '__main__':
    app.run(debug=True)

