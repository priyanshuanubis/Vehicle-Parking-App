# Vehicle Parking App - V1

## 📌 Overview
The **Vehicle Parking App - V1** is a Flask-based web application designed to manage parking lots, parking spots, and reservations for 4-wheeler vehicles. It supports two roles:
- **Admin**: Can manage parking lots, spots, and view reservations.
- **Users**: Can register, log in, and reserve parking spots.

This project was developed as part of the **Modern Application Development I** course.

---

## 🚀 Features
- User authentication (registration & login)
- Admin dashboard for managing:
  - Parking lots
  - Parking spots
  - Reservations
- User dashboard for:
  - Viewing available spots
  - Reserving parking
- Responsive UI with **Bootstrap**
- SQLite database for data persistence

---

## 🛠️ Tech Stack
- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, Bootstrap, Jinja2 templates
- **Database**: SQLite
- **Security**: Werkzeug for password hashing

---

## 📂 Project Structure
```
📁 VehicleParkingApp
│── app.py               # Main Flask application
│── ext.py               # Database connection helpers
│── models.py            # Database models & queries
│── static/
│   └── style.css        # Custom styles
│── templates/           # HTML templates
│── instance/
│   └── parking.db       # SQLite database
│── ParkingApp_Report_PriyanshuRaj.pdf # Project report
```

---

## ⚙️ Installation & Setup
### 1️⃣ Clone the repository
```bash
git clone https://github.com/your-username/vehicle-parking-app.git
cd vehicle-parking-app
```

### 2️⃣ Create & activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate   # For Mac/Linux
venv\Scripts\activate      # For Windows
```

### 3️⃣ Install dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Run the app
```bash
python app.py
```
The app will be available at **http://127.0.0.1:5000/**

---

## 🔑 Default Admin Credentials
```
Username: admin
Password: AdminPriyanshu
```
*(You can modify these in `app.py`)*

---

## 📸 Screenshots
*(Add screenshots of your app here)*

---

## 📜 License
This project is licensed under the **MIT License**.  
Feel free to use, modify, and distribute as per the license terms.

---

## ✨ Author
**Priyanshu Raj**  
🚀 GitHub: [priyanshuanubis](https://github.com/priyanshuanubis)  
📧 Email: 24f2008980@ds.study.iitm.ac.in
