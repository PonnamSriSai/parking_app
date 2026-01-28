# 🚗 VEPASY – Vehicle Parking System

A **multi-user web-based Vehicle Parking System** built using **Flask**, designed to manage **4-wheeler parking lots, parking spots, and vehicle bookings** with separate dashboards for **Admins** and **Users**.  
This project is developed for **academic evaluation** and **GitHub portfolio showcasing**.

---

## 👤 Author

**Name:** PONNAM SRI SAI   
**Email:** ponnamsrisai63015@gmail.com 

I am a Computer Science student with a strong interest in Python and real-world web application development. I completed my Pre-University Course at **Rajiv Gandhi University of Knowledge Technologies, Nuzvid**, and I am currently pursuing my Bachelor’s degree at the same university. I am from **Prakasam district, Andhra Pradesh**.

---

## 📌 Project Description

VEPASY is a **role-based parking management system** that allows administrators to manage parking lots and monitor system usage, while users can book and release parking spots.  
The system tracks parking duration and pricing and provides **visual summaries** using charts.

---

## ✨ Features

### 👨‍💼 Admin
- Secure admin login
- Create and manage parking lots
- Define parking capacity and pricing
- View registered users
- Monitor parking occupancy
- Analyze parking statistics using charts

### 👤 User
- User registration and authentication
- Book available parking spots
- Release occupied parking spots
- View parking history and summaries
- Track parking duration and total cost

---

## 🧱 Technology Stack

### Backend
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-Bcrypt
- Flask-WTF

### Database
- SQLite (lightweight and serverless)

### Frontend
- HTML with Jinja2 templates
- Bootstrap for responsive UI
- Custom CSS
- JavaScript for interactivity
- Chart.js for data visualization

---

## 🗂️ Project Structure
```
.
├── app.py
├── controllers/
│ └── forms.py
├── models/
│ └── models.py
├── instance/
│ └── database.sqlite3
├── static/
│ ├── css/
│ │ └── styles.css
│ └── images/
│ ├── schema.png
│ └── web_icon.png
├── templates/
│ ├── base.html
│ ├── login.html
│ ├── signup.html
│ ├── admin_dashboard.html
│ ├── admin_summary.html
│ ├── admin_users.html
│ ├── admin_parking_spot.html
│ ├── add_parking_lot.html
│ ├── user_dashboard.html
│ ├── user_book.html
│ ├── user_release.html
│ ├── user_summary.html
│ ├── edit_profile.html
│ ├── index.html
│ └── error_403.html
├── db_schema.py
├── requirements.txt
└── README.md
```

---

## 🗄️ Database Schema

### User
- id
- user_email (unique)
- hash_password
- full_name
- address
- pin_code
- vehicle_no
- active

### Admin
- id
- admin_email (unique)
- hash_password
- full_name
- address
- pin_code  
(Admin is created during database initialization)

### ParkingLot
- id
- name
- occu_spots
- max_spots
- price_per_hour
- prime_location
- pin_code
- address

### ParkingSpot
- id
- lot_id (FK → ParkingLot)
- status (0 = occupied, 1 = available)

### Booking
- id
- spot_id (FK → ParkingSpot)
- user_id (FK → User)
- vehicle_no
- boarding_time
- leaving_time
- total_price

---

## 🧠 Design Highlights

- Clear separation of **Admin** and **User** roles
- Normalized database schema with strong relationships
- One-to-many relationship between ParkingLot and ParkingSpot
- Secure password storage using Bcrypt
- Extensible architecture for future features
- Clean and modular project structure

---

## 🚀 Setup & Execution

1. Clone the repository
2. Create a virtual environment and activate it
3. Install dependencies:
```bash
pip install -r requirements.txt
```
4. Initialize the database:
```bash
python db_schema.py
```
5. Run the application:
```bash
flask run
```
6. Open the browser and navigate to:
```bash
http://127.0.0.1:5000/
```

---

## 📈 Future Scope

- REST API development for mobile or external clients
- Improved UI aesthetics
- Enhanced security and role-based access control
- Advanced analytics and reporting features

---

## 🎥 Demo Video

Project walkthrough video:  
https://drive.google.com/file/d/1R_s4KdpBnJkl-wbGVL8GLnAMesTeyoYz/view?usp=sharing

---

## 📜 License

This project is developed for educational purposes.

