from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from models import db, Admin, User, ParkingLot, ParkingSpot, Booking
from functools import wraps

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'

# Extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Admin-only route decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash("Admin access required.", "danger")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Ensure admin exists
with app.app_context():
    db.create_all()
    admin = Admin.query.filter_by(username='Admin').first()
    if not admin:
        admin = Admin(
            username='Admin',
            password=generate_password_hash('AdminPriyanshu')
        )
        db.session.add(admin)
        db.session.commit()

# Routes
@app.route('/')
def home():
    return render_template('ml.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if session.get('role') == 'admin':
        return "Admins cannot register.", 403

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        username = request.form['username']
        password = request.form['password']

        existing = User.query.filter_by(username=username).first()
        if existing:
            flash("Username already exists", "danger")
            return redirect(url_for('register'))

        new_user = User(
            name=name,
            email=email,
            phone=phone,
            username=username,
            password=generate_password_hash(password),
            role='user'
        )
        db.session.add(new_user)
        db.session.commit()
        flash("Registered successfully", "success")
        return redirect(url_for('login'))

    return render_template('suf.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Admin login
        admin = Admin.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password, password):
            session['role'] = 'admin'
            return redirect(url_for('ah'))

        # User login
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('upv'))

        flash("Invalid credentials", "danger")

    return render_template('ae.html')

@app.route('/logout')
def logout():
    if session.get('role') == 'admin':
        session.clear()
    else:
        logout_user()
    return redirect(url_for('login'))

# ========================
# Admin-only routes
# ========================

@app.route('/admin/dashboard')
@admin_required
def ah():
    return render_template('ah.html')

@app.route('/admin/summary')
@admin_required
def ao():
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    active_users = User.query.filter_by(role='user').count()

    return render_template('ao.html',
                           total_lots=total_lots,
                           total_spots=total_spots,
                           active_users=active_users,)

@app.route('/lots/manage')
@admin_required
def lmv():
    lots = ParkingLot.query.all()
    return render_template('lmv.html', lots=lots)

@app.route('/lot/create', methods=['GET', 'POST'])
@admin_required
def lsu():
    if request.method == 'POST':
        new_lot = ParkingLot(
            name=request.form['name'],
            address=request.form['address'],
            pincode=request.form['pincode'],
            price=float(request.form['price']),
            max_spots=int(request.form['max_spots'])
        )
        db.session.add(new_lot)
        db.session.commit()

        for i in range(1, new_lot.max_spots + 1):
            spot = ParkingSpot(
                lot_id=new_lot.id,
                spot_number=f"S{i}",
                status='A'
            )
            db.session.add(spot)
        db.session.commit()

        flash('Parking lot and spots created successfully.', 'success')
        return redirect(url_for('lmv'))
    return render_template('lsu.html')

@app.route('/lot/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def nle(id):
    lot = ParkingLot.query.get_or_404(id)
    if request.method == 'POST':
        lot.name = request.form['name']
        lot.address = request.form['address']
        lot.pincode = request.form['pincode']
        lot.price = float(request.form['price'])
        lot.max_spots = int(request.form['max_spots'])
        db.session.commit()
        flash('Parking lot updated successfully.', 'success')
        return redirect(url_for('lmv'))
    return render_template('nle.html', lot=lot)

@app.route('/lot/delete/<int:lot_id>', methods=['POST'])
@admin_required
def delete_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    db.session.delete(lot)
    db.session.commit()
    flash('Parking lot deleted successfully.', 'success')
    return redirect(url_for('lmv'))

@app.route('/spot/status')
@admin_required
def cps():
    lots = ParkingLot.query.all()
    for lot in lots:
        try:
            lot.spots.sort(key=lambda s: int(s.spot_number.replace('S', '')))
        except:
            pass
    return render_template('cps.html', lots=lots)

@app.route('/users')
@admin_required
def rpa():
    users = User.query.filter_by(role='user').all()
    return render_template('rpa.html', users=users)

# ========================
# User-only routes
# ========================

@app.route('/select_lot')
@login_required
def select_lot():
    current_booking = Booking.query.filter_by(user_id=current_user.id, is_active=True).first()
    if current_booking:
        flash('You already have an active booking. Please release it before booking a new spot.', 'danger')
        return redirect(url_for('upv'))
    lots = ParkingLot.query.all()
    return render_template('sl.html', lots=lots)


@app.route('/book/<int:lot_id>', methods=['GET', 'POST'])
@login_required
def rvs(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)

    if request.method == 'POST':
        selected_spot_id = request.form.get('spot_id')
        spot = ParkingSpot.query.get_or_404(selected_spot_id)

        if spot.status != 'A':
            flash("Spot already booked.", "danger")
            return redirect(url_for('rvs', lot_id=lot_id))

        # Mark spot as booked
        spot.status = 'B'

        # Create booking
        booking = Booking(
            user_id=current_user.id,
            lot_id=lot.id,
            spot_id=spot.id,
            booking_time=datetime.now(),
            is_active=True
        )
        db.session.add(booking)
        db.session.commit()

        flash("Spot booked successfully!", "success")
        return redirect(url_for('upv'))

    # Show only available spots
    available_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').all()
    return render_template('rvs.html', lot=lot, available_spots=available_spots)

@app.route('/release/<int:booking_id>', methods=['POST'])
@login_required
def release_spot(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        abort(403)

    if booking.release_time is None:
        booking.release_time = datetime.now()
        booking.spot.status = 'A'

        # Calculate amount and create payment
        duration = (booking.release_time - booking.booking_time).total_seconds() / 3600
        amount = round(duration * booking.lot.price, 2)

        db.session.commit()

    return redirect(url_for('upv'))



@app.route("/upv")
@login_required
def upv():
    # Get the active booking (not released)
    active_booking = Booking.query.filter_by(user_id=current_user.id, release_time=None).first()

    # Get booking history (exclude active one)
    booking_history = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_time.desc()).all()


    return render_template(
        "upv.html",
        active_booking=active_booking,
        booking_history=booking_history,
    )

@app.route('/history')
@login_required
def mph():
    history = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_time.desc()).all()
    return render_template('mph.html', history=history)





# ========================
# Run app
# ========================
if __name__ == '__main__':
    app.run(debug=True)