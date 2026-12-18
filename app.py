from flask import Flask, render_template, request, redirect, url_for, session, flash
import urllib.request
import json
import sqlite3

from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = "smarttour_chitradurga_secret_2026"

DATABASE = "smarttour.db"


# DATABASE CONNECTION

def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# WEATHER FUNCTION

def get_weather():

    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=14.2251"
        "&longitude=76.3980"
        "&current=temperature_2m,relative_humidity_2m,"
        "apparent_temperature,precipitation,weather_code,wind_speed_10m"
        "&timezone=Asia%2FKolkata"
    )

    try:
        request_weather = urllib.request.Request(
            url,
            headers={"User-Agent": "SmartTour"}
        )

        with urllib.request.urlopen(request_weather, timeout=10) as response:
            data = json.loads(response.read().decode())

        current = data["current"]

        weather_codes = {
            0: "Clear Sky ☀️",
            1: "Mainly Clear 🌤️",
            2: "Partly Cloudy ⛅",
            3: "Overcast ☁️",
            45: "Foggy 🌫️",
            48: "Foggy 🌫️",
            51: "Light Drizzle 🌦️",
            53: "Drizzle 🌦️",
            55: "Heavy Drizzle 🌧️",
            61: "Light Rain 🌧️",
            63: "Moderate Rain 🌧️",
            65: "Heavy Rain 🌧️",
            71: "Light Snow ❄️",
            80: "Rain Showers 🌦️",
            81: "Rain Showers 🌧️",
            82: "Heavy Rain Showers 🌧️",
            95: "Thunderstorm ⛈️"
        }

        return {
            "temperature": current["temperature_2m"],
            "feels_like": current["apparent_temperature"],
            "humidity": current["relative_humidity_2m"],
            "wind_speed": current["wind_speed_10m"],
            "condition": weather_codes.get(
                current["weather_code"],
                "Weather information"
            ),
            "precipitation": current["precipitation"]
        }

    except Exception as error:
        print("Weather Error:", error)
        return None


# LOGIN PAGE

@app.route('/login')
def login():

    if session.get("user_id"):
        return redirect(url_for('home'))

    return render_template('login.html')


# SIGNUP

@app.route('/signup', methods=['POST'])
def signup():

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    confirm_password = request.form.get('confirm_password', '')

    if not name or not email or not password:
        flash("Please fill in all required fields.")
        return redirect(url_for('login'))

    if password != confirm_password:
        flash("Passwords do not match.")
        return redirect(url_for('login'))

    if len(password) < 8:
        flash("Password must contain at least 8 characters.")
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE email = ?",
        (email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        connection.close()
        flash("This email is already registered. Please login.")
        return redirect(url_for('login'))

    hashed_password = generate_password_hash(password)

    cursor.execute("""
        INSERT INTO users (name, email, password)
        VALUES (?, ?, ?)
    """, (name, email, hashed_password))

    connection.commit()

    user_id = cursor.lastrowid

    connection.close()

    session['user_id'] = user_id
    session['user_name'] = name
    session['user_email'] = email

    flash("Account created successfully!")

    return redirect(url_for('home'))


# LOGIN VERIFICATION

@app.route('/login', methods=['POST'])
def login_user():

    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')

    connection = get_db_connection()

    user = connection.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    connection.close()

    if user and check_password_hash(user['password'], password):

        session['user_id'] = user['id']
        session['user_name'] = user['name']
        session['user_email'] = user['email']

        flash("Welcome back!")

        return redirect(url_for('home'))

    flash("Invalid email or password. Please try again.")

    return redirect(url_for('login'))


# LOGOUT

@app.route('/logout')
def logout():

    session.clear()

    flash("You have been logged out.")

    return redirect(url_for('login'))


# DASHBOARD

@app.route('/')
def home():

    if not session.get('user_id'):
        return redirect(url_for('login'))

    weather = get_weather()

    return render_template(
        'dashboard.html',
        weather=weather
    )


# TRIP PLANNER

@app.route('/trip-planner')
def trip_planner():
    return render_template('trip_planner.html')


# HOTELS

@app.route('/hotel')
def hotel():
    return render_template('hotel.html')


# RESTAURANTS

@app.route('/food')
def food():
    return render_template('food.html')


# MEDICAL SHOPS

@app.route('/medical')
def medical():
    return render_template('medical.html')


# HOSPITALS

@app.route('/hospital')
def hospital():
    return render_template('hospital.html')


# AI ASSISTANT

@app.route('/ai-assistant')
def ai_assistant():
    return render_template('ai_assistant.html')

@app.route('/emergency')
def emergency():
    return render_template('emergency.html')


if __name__ == '__main__':
    app.run(debug=True)