# Name : PONNAM SRI SAI
# Created on : 2025
# Time : 12:00 PM
# Purpose : WTForms form definitions for VEPASY (Vehicle Parking System)

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, EmailField, TextAreaField, IntegerField, SubmitField, DateTimeField
from wtforms.validators import DataRequired, Email, EqualTo, NumberRange, Length, ValidationError
from datetime import datetime

from models.models import User, Admin


class UserSignupForm(FlaskForm):
    """Form for user registration."""
    
    def validate_email(self, new_user_email):
        """Check if email already exists."""
        if User.query.filter_by(user_email=new_user_email.data).first():
            raise ValidationError("Email already exists. Please login or use a different email.")
    
    full_name = StringField(
        'Full Name',
        validators=[DataRequired(), Length(min=1, max=50, message="Name must be 1-50 characters.")]
    )
    email = EmailField('Email Address', validators=[DataRequired(), Email()])
    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=8, message="Password must be at least 8 characters.")]
    )
    confirm_password = PasswordField(
        'Confirm Password',
        validators=[DataRequired(), EqualTo('password', message='Passwords must match.')]
    )
    vehicle_number = StringField(
        'Vehicle Number',
        validators=[DataRequired(), Length(min=1, message="Vehicle number is required.")]
    )
    pin_code = IntegerField(
        'Pin Code',
        validators=[DataRequired(), NumberRange(min=100000, max=999999, message="Enter a valid 6-digit PIN code.")]
    )
    address = TextAreaField('Address', validators=[DataRequired()])
    submit = SubmitField('Signup')


class UserLoginForm(FlaskForm):
    """Form for user login."""
    
    def validate_email(self, requested_user_email):
        """Check if email exists."""
        user = User.query.filter_by(user_email=requested_user_email.data).first()
        if not user:
            raise ValidationError("Email doesn't exist. Please register or enter a correct email.")
    
    email = EmailField('Email Address', validators=[DataRequired(), Email()])
    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=8, message="Password must be at least 8 characters.")]
    )
    submit = SubmitField('Login')


class AdminLoginForm(FlaskForm):
    """Form for admin login."""
    
    def validate_email(self, requested_admin_email):
        """Check if admin email exists."""
        admin = Admin.query.filter_by(admin_email=requested_admin_email.data).first()
        if not admin:
            raise ValidationError("Admin email doesn't exist.")
    
    email = EmailField('Email Address', validators=[DataRequired(), Email()])
    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=1, message="Password is required.")]
    )
    submit = SubmitField('Login')


class AddParkingLotForm(FlaskForm):
    """Form for adding/editing parking lots."""
    
    lot_name = StringField(
        'Parking Lot Name',
        validators=[DataRequired(), Length(min=1, max=50, message="Name must be 1-50 characters.")]
    )
    max_spots = IntegerField(
        'Number of Parking Spots',
        validators=[DataRequired(), NumberRange(min=1, max=999, message="Enter valid number of spots (1-999).")]
    )
    price = IntegerField(
        'Price per Hour (₹)',
        validators=[DataRequired(), NumberRange(min=0, message="Enter a valid price.")]
    )
    prime_location = StringField(
        'Prime Location / Main City',
        validators=[DataRequired(), Length(min=1, message="Location name is required.")]
    )
    pin_code = IntegerField(
        'Pin Code',
        validators=[DataRequired(), NumberRange(min=100000, max=999999, message="Enter a valid 6-digit PIN code.")]
    )
    address = TextAreaField('Address', validators=[DataRequired()])
    submit = SubmitField("Add Parking Lot")


class UserBookingForm(FlaskForm):
    """Form for booking a parking spot."""
    
    boarding_time = DateTimeField(
        'Boarding Time',
        format='%Y-%m-%d %H:%M:%S',
        default=datetime.now,
        render_kw={"readonly": True}
    )
    vehicle_number = StringField(
        'Vehicle Number',
        validators=[DataRequired(), Length(min=1, message="Vehicle number is required.")]
    )
    submit = SubmitField("Book Spot")


class UserReleaseForm(FlaskForm):
    """Form for releasing a parking spot."""
    
    leaving_time = DateTimeField(
        'Releasing Time',
        format='%Y-%m-%d %H:%M:%S',
        default=datetime.now,
        render_kw={"readonly": True}
    )
    total_hours = IntegerField(
        'Hours Parked',
        render_kw={"readonly": True}
    )
    total_price = IntegerField(
        'Total Cost (₹)',
        render_kw={"readonly": True}
    )
    submit = SubmitField("Release Spot")


class EditUserProfileForm(FlaskForm):
    """Form for editing user profile."""
    
    full_name = StringField(
        'Full Name',
        validators=[DataRequired(), Length(min=1, max=50)]
    )
    vehicle_number = StringField(
        'Vehicle Number',
        validators=[DataRequired(), Length(min=1)]
    )
    pin_code = IntegerField(
        'Pin Code',
        validators=[DataRequired(), NumberRange(min=100000, max=999999)]
    )
    address = TextAreaField('Address', validators=[DataRequired()])
    submit = SubmitField('Update Profile')


class EditAdminProfileForm(FlaskForm):
    """Form for editing admin profile."""
    
    full_name = StringField(
        'Full Name',
        validators=[DataRequired(), Length(min=1, max=50)]
    )
    pin_code = IntegerField(
        'Pin Code',
        validators=[DataRequired(), NumberRange(min=100000, max=999999)]
    )
    address = TextAreaField('Address', validators=[DataRequired()])
    submit = SubmitField('Update Profile')

