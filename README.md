# 🏋️ StrongMan - Gym Management System

A comprehensive **Gym Management System** built with **Python** and **Django** that helps gym administrators efficiently manage members, trainers, memberships, workout schedules, bookings, and fitness activities through a centralized dashboard.

---

# 📸 Screenshots

## Login Page

![Login](screenshots/login.png)

---

## Admin Dashboard

![Dashboard](screenshots/dashboard.png)

---

## Member Management

![Members](screenshots/members.png)

---

## Trainer Management

![Trainer](screenshots/trainers.png)

---

## Membership Plans

![Membership](screenshots/membership.png)

---

## Workout Schedule

![Workout](screenshots/workout.png)

---

## Booking System

![Booking](screenshots/booking.png)

---

## User Profile

![Profile](screenshots/profile.png)

---

# 📖 Overview

StrongMan is a role-based Gym Management System designed to simplify gym operations.

The system allows administrators to manage:

- Members
- Trainers
- Membership Plans
- Workout Sessions
- Bookings
- Workout Logs

The application uses Django's powerful ORM and PostgreSQL database while providing a responsive and user-friendly interface.

---

# ✨ Features

## 🔐 Authentication

- User Registration
- Secure Login
- Logout
- Custom User Model
- Role-Based Authentication

---

## 👤 User Management

- Add Members
- Edit Member Details
- Delete Members
- Upload Profile Image

---

## 💪 Trainer Management

- Add Trainer
- Update Trainer Details
- Delete Trainer
- Assign Workout Sessions

---

## 🏋 Membership Management

- Create Membership Plans
- Membership Duration
- Membership Pricing
- Membership Status

---

## 📅 Workout Management

- Create Workout Schedule
- Assign Trainer
- Exercise Details
- Session Timing

---

## 📒 Workout Logs

- Track Daily Workouts
- Workout History
- Progress Monitoring

---

## 📆 Booking Management

- Book Workout Session
- Booking Status
- Session Availability

---

## 📊 Dashboard

- Total Members
- Total Trainers
- Membership Statistics
- Workout Summary
- Booking Overview

---

# 🛠 Tech Stack

| Technology | Description |
|------------|-------------|
| Python | Backend Language |
| Django | Web Framework |
| PostgreSQL | Database |
| HTML5 | Markup |
| CSS3 | Styling |
| Bootstrap | Responsive Design |
| JavaScript | Frontend Interaction |
| Django ORM | Database ORM |

---

# 📂 Project Structure

```
python-gym-project/
│
├── media/
├── static/
├── templates/
├── screenshots/
│
├── new_app/
│   ├── migrations/
│   ├── admin.py
│   ├── adminviews.py
│   ├── forms.py
│   ├── models.py
│   ├── signals.py
│   ├── trainerviews.py
│   ├── userviews.py
│   ├── urls.py
│   └── views.py
│
├── strongman/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── manage.py
├── requirements.txt
└── README.md
```

---

# ⚙️ Prerequisites

Before running the project, install the following software:

- Python 3.11 or above
- PostgreSQL
- Git
- VS Code (Recommended)

---

# 🚀 Installation Guide

## Step 1: Clone Repository

```bash
git clone https://github.com/adarshsj006/python-gym-project.git
```

---

## Step 2: Open Project

```bash
cd python-gym-project
```

---

## Step 3: Create Virtual Environment

Windows

```bash
python -m venv venv
```

Linux/macOS

```bash
python3 -m venv venv
```

---

## Step 4: Activate Virtual Environment

Windows

```bash
venv\Scripts\activate
```

Linux/macOS

```bash
source venv/bin/activate
```

---

## Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

If you don't have a requirements.txt file yet:

```bash
pip install django
pip install psycopg2
pip install pillow
```

Generate it with:

```bash
pip freeze > requirements.txt
```

---

# 🐘 PostgreSQL Setup

## Create Database

Open PostgreSQL and create a database:

```sql
CREATE DATABASE strongman_db;
```

---

## Update Database Settings

Open:

```
strongman/settings.py
```

Update the `DATABASES` section:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "strongman_db",
        "USER": "postgres",
        "PASSWORD": "your_password",
        "HOST": "localhost",
        "PORT": "5432",
    }
}
```

---

# 🔄 Apply Migrations

```bash
python manage.py makemigrations
```

```bash
python manage.py migrate
```

---

# 👤 Create Superuser

```bash
python manage.py createsuperuser
```

Enter:

```
Username
Email
Password
```

---

# ▶️ Run Development Server

```bash
python manage.py runserver
```

Open your browser:

```
http://127.0.0.1:8000/
```

---

# 👥 User Roles

## Admin

- Manage Members
- Manage Trainers
- Manage Bookings
- Membership Plans
- Workout Management

---

## Trainer

- View Assigned Members
- Manage Workout Schedule
- Track Workout Logs

---

## Member

- Book Sessions
- View Membership
- Workout Details
- Profile Management

---

# 📦 Installed Packages

```
Django
Pillow
psycopg2
Bootstrap
```

---

# 📈 Future Enhancements

- Payment Gateway
- Email Notifications
- SMS Alerts
- REST API
- Mobile App
- AI Workout Recommendation
- BMI Calculator
- Reports & Analytics

---

# 📚 Learning Outcomes

This project demonstrates:

- Django Authentication
- Custom User Model
- PostgreSQL Integration
- CRUD Operations
- Role-Based Access Control
- Model Relationships
- Django Forms
- Static & Media Files
- Responsive UI
- File Uploads

---

# 🤝 Contributing

Contributions are welcome.

1. Fork the repository
2. Create a new branch

```bash
git checkout -b feature-name
```

3. Commit changes

```bash
git commit -m "Added new feature"
```

4. Push

```bash
git push origin feature-name
```

5. Open a Pull Request

---

# 👨‍💻 Author

**Adarsh Shanty**

Python Full Stack Developer

GitHub:
https://github.com/adarshsj006

---

# 📄 License

This project is created for educational and portfolio purposes.

---

# ⭐ Support

If you found this project helpful, don't forget to ⭐ star the repository.
