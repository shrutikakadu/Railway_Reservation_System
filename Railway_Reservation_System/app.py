from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from db_config import get_db_connection
from decimal import Decimal

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)

# ---------------------- FRONTEND ROUTES ----------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/services")
def services_page():
    return render_template("services.html")

@app.route("/services.html")
def services_page2():
    return render_template("services.html")


@app.route("/book_ticket")
def book_ticket():
    return render_template("book_ticket.html")


@app.route("/view_schedule")
def view_schedule():
    return render_template("view_schedule.html")


@app.route("/cancel_ticket")
def cancel_ticket():
    return render_template("cancel_ticket.html")


@app.route("/my_bookings")
def my_bookings():
    return render_template("my_bookings.html")


@app.route("/confirm_booking.html")
def confirm_booking_page():
    return render_template("confirm_booking.html")


# ---------------------- AUTH ROUTES ----------------------

@app.route('/signup', methods=['POST'])
def signup():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    if cursor.fetchone():
        cursor.close()
        db.close()
        return jsonify({'success': False, 'message': 'Email already registered'})

    cursor.execute(
        "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
        (name, email, password)
    )
    db.commit()

    cursor.close()
    db.close()
    return jsonify({'success': True, 'message': 'Account created successfully'})


@app.route('/login', methods=['POST'])
def login():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    cursor.execute(
        "SELECT * FROM users WHERE email = %s AND password = %s",
        (email, password)
    )
    user = cursor.fetchone()

    if user:
        # Log login activity
        cursor.execute("INSERT INTO login_activity (user_id) VALUES (%s)", (user["id"],))
        db.commit()

        cursor.close()
        db.close()
        return jsonify({'success': True, 'message': 'Login successful', 'user': user})
    else:
        cursor.close()
        db.close()
        return jsonify({'success': False, 'message': 'Invalid email or password'}), 401


@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})


# ---------------------- BOOKING & CANCELLATION API ----------------------

@app.route('/api/book_ticket', methods=['POST'])
def book_ticket_api():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    data = request.get_json()

    user_id = data.get('user_id')
    train_id = data.get('train_id')
    class_type = data.get('class_type')
    passengers = int(data.get('passengers'))

    # 1️⃣ Fetch train details
    cursor.execute("SELECT * FROM trains WHERE id = %s", (train_id,))
    train = cursor.fetchone()

    if not train:
        cursor.close()
        db.close()
        return jsonify({'success': False, 'message': 'Train not found'})

    # 2️⃣ Check remaining capacity
    if train['remaining_seats'] < passengers:
        cursor.close()
        db.close()
        return jsonify({'success': False, 'message': f'Only {train["remaining_seats"]} seats available'})

    # 3️⃣ Determine fare based on class
    class_fare_map = {
        'Sleeper': train['fare_sleeper'],
        'AC 3 Tier': train['fare_ac3'],
        'AC 2 Tier': train['fare_ac2'],
        'First Class': train['fare_first'],
        'AC Chair': train['fare_chair']
    }

    fare_per_passenger = class_fare_map.get(class_type, 0)
    total_fare = fare_per_passenger * passengers

    # 4️⃣ Insert booking
    cursor.execute("""
        INSERT INTO bookings 
        (user_id, train_name, source, destination, travel_date, class_type, passengers, fare, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Confirmed')
    """, (user_id, train['train_name'], train['source'], train['destination'],
          data.get('travel_date'), class_type, passengers, total_fare))
    db.commit()
    booking_id = cursor.lastrowid

    # 5️⃣ Log booking activity
    cursor.execute("INSERT INTO booking_activity (booking_id, action) VALUES (%s, 'Booked')", (booking_id,))
    db.commit()

    # 6️⃣ Update remaining seats
    cursor.execute("UPDATE trains SET remaining_seats = remaining_seats - %s WHERE id = %s", (passengers, train_id))
    db.commit()

    cursor.close()
    db.close()
    return jsonify({
        'success': True,
        'message': f'🎫 Ticket booked successfully! Total Fare: ₹{total_fare}',
        'booking_id': booking_id
    })


@app.route('/api/trains', methods=['GET'])
def get_trains():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, train_name, source, destination, remaining_seats, 
               fare_sleeper, fare_ac3, fare_ac2, fare_first, fare_chair 
        FROM trains
    """)
    trains = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify({'success': True, 'trains': trains})


@app.route('/api/train_schedule', methods=['GET'])
def train_schedule():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM trains ORDER BY departure_time")
    trains = cursor.fetchall()
    cursor.close()
    db.close()

    # Convert decimals and time objects to strings
    for train in trains:
        train['fare_sleeper'] = float(train['fare_sleeper'])
        train['fare_ac3'] = float(train['fare_ac3'])
        train['fare_ac2'] = float(train['fare_ac2'])
        train['fare_first'] = float(train['fare_first'])
        train['fare_chair'] = float(train['fare_chair'])
        train['departure_time'] = str(train['departure_time'])
        train['arrival_time'] = str(train['arrival_time'])

    return jsonify({'success': True, 'trains': trains})


@app.route('/api/cancel_ticket', methods=['POST'])
def cancel_ticket_api():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    data = request.get_json()
    booking_id = data.get('booking_id')

    # Update booking status
    cursor.execute("UPDATE bookings SET status = 'Cancelled' WHERE id = %s", (booking_id,))
    db.commit()

    # Log activity
    cursor.execute("INSERT INTO booking_activity (booking_id, action) VALUES (%s, 'Cancelled')", (booking_id,))
    db.commit()

    # Insert into cancellations
    cursor.execute("INSERT INTO cancellations (booking_id) VALUES (%s)", (booking_id,))
    db.commit()

    cursor.close()
    db.close()
    return jsonify({'success': True, 'message': '❌ Ticket cancelled successfully!'})


# ---------------------- FETCH BOOKINGS ----------------------

@app.route('/api/my_bookings/<int:user_id>', methods=['GET'])
def my_bookings_api(user_id):
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    query = "SELECT * FROM bookings WHERE user_id = %s ORDER BY travel_date DESC"
    cursor.execute(query, (user_id,))
    bookings = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify({'success': True, 'bookings': bookings})


@app.route('/api/all_bookings', methods=['GET'])
def all_bookings():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    query = """
        SELECT u.id AS user_id, u.name AS user_name, u.email, 
               b.train_name, b.source, b.destination, b.travel_date, 
               b.class_type, b.passengers, b.fare, b.status
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        ORDER BY b.travel_date DESC
    """
    cursor.execute(query)
    bookings = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify({'success': True, 'bookings': bookings})


# ---------------------- BOOKING ACTIVITY ----------------------

@app.route('/api/booking_activity', methods=['GET'])
def view_booking_activity():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT ba.id AS log_id, u.name AS user_name, b.train_name, 
               ba.action, ba.action_time
        FROM booking_activity ba
        JOIN bookings b ON ba.booking_id = b.id
        JOIN users u ON b.user_id = u.id
        ORDER BY ba.action_time DESC
    """)
    logs = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify({'success': True, 'activity': logs})


# ---------------------- RUN APP ----------------------

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
