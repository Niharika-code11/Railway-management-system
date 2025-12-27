from rail_api import get_trains, get_seat_availability, get_live_status
from flask import Flask, render_template, request, redirect, url_for, session, make_response
import json
import os
from datetime import datetime
from flask_mail import Mail, Message

app = Flask(__name__, template_folder="Templates")
app.secret_key = 'super secret key'
app.config['SESSION_TYPE'] = 'filesystem'

# ---------------- MAIL CONFIG ----------------
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = 'chsiddu2002@gmail.com'
app.config['MAIL_PASSWORD'] = '****'
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True
mail = Mail(app)

USERS_FILE = 'users.json'

# ---------------- BASIC ROUTES ----------------
@app.route("/")
def homepage():
    return render_template("home.html")

@app.route("/t&c")
def tandc():
    return render_template("t&c.html")

@app.route("/privacypolicy")
def privacy():
    return render_template("privacypolicy.html")

@app.route("/travelupdates")
def travel_updates():
    return render_template("travelupdates.html")

# ---------------- REGISTER STEP 1 ----------------
@app.route("/register1", methods=["GET", "POST"])
def register1():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        securityquestion = request.form["securityquestion"]
        securityanswer = request.form["securityanswer"]

        session['registername'] = username

        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r') as f:
                users = json.load(f)
        else:
            users = []

        for user in users:
            if user['username'] == username:
                return render_template(
                    "registration1.html",
                    validuserid="(User Id already present)"
                )

        users.append({
            "username": username,
            "password": password,
            "securityquestion": securityquestion,
            "securityanswer": securityanswer
        })

        with open(USERS_FILE, "w") as f:
            json.dump(users, f, indent=4)

        return redirect(url_for("register2"))

    return render_template("registration1.html")

# ---------------- REGISTER STEP 2 ----------------
@app.route("/register2", methods=["GET", "POST"])
def register2():
    if request.method == "POST":
        return redirect(url_for("register3"))
    return render_template("registration2.html")

# ---------------- REGISTER STEP 3 ----------------
@app.route("/register3", methods=["GET", "POST"])
def register3():
    if request.method == "POST":
        username = session.get("registername")

        user_info = {
            "fname": request.form["fname"],
            "mname": request.form["mname"],
            "lname": request.form["lname"],
            "occupation": request.form["occupation"],
            "dob": request.form["DOB"],
            "maritalstatus": request.form["martialstatus"],
            "country": request.form["country"],
            "sex": request.form["sex"],
            "email": request.form["email"],
            "mobileno": request.form["mobileno"]
        }

        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r") as f:
                users = json.load(f)
        else:
            users = []

        for user in users:
            if user["username"] == username:
                user.update(user_info)
                break

        with open(USERS_FILE, "w") as f:
            json.dump(users, f, indent=4)

        session.pop("registername", None)
        return redirect(url_for("login"))

    return render_template("registration3.html")

# ---------------- LOGIN ----------------
@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/login1", methods=["POST"])
def login1():
    username = request.form["username"]
    password = request.form["password"]
    session["ID"] = username

    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            users = json.load(f)
    else:
        users = []

    user = next((u for u in users if u["username"] == username), None)

    if user and user["password"] == password:
        return redirect(url_for("searchpage"))

    return render_template("login.html", validuserid="(Wrong credentials)")

# ---------------- SEARCH ----------------
@app.route("/searchpage")
def searchpage():
    return render_template("search.html")

@app.route("/search", methods=["POST"])
def search():
    src = request.form["src"]
    dest = request.form["dest"]
    date = datetime.strptime(request.form["date"], "%Y-%m-%d")

    try:
        trains = get_trains(src, dest, date)
        return render_template("search.html", trains=trains)
    except Exception as e:
        return render_template("search.html", message=str(e))

# ---------------- TICKET DOWNLOAD ----------------
@app.route("/ticket/download", methods=["POST"])
def download_ticket():
    ticket_data = json.loads(request.form["ticket_data"])

    ticket_text = f"""
Train Ticket Confirmation

Passenger Name: {ticket_data['passenger_name']}
Age: {ticket_data['age']}
Gender: {ticket_data['gender']}
Train Number: {ticket_data['train_number']}
Class: {ticket_data['class_type']}
Fare: ₹{ticket_data['fare']}
Seats Booked: {ticket_data['seats']}
Booking Date: {ticket_data['date']}
"""

    response = make_response(ticket_text)
    response.headers["Content-Disposition"] = "attachment; filename=ticket.txt"
    response.headers["Content-Type"] = "text/plain"
    return response

# ---------------- PASSENGER ----------------
@app.route("/npass/<train_number>/<fare>/<cls>/<seats>", methods=["GET", "POST"])
def passenger_details(train_number, fare, cls, seats):
    if request.method == "POST":
        phone = request.form["phone"]
        ticket_id = f"TKT{train_number}{phone[-4:]}"
        return render_template("ticket.html", ticket_id=ticket_id, **request.form)

    return render_template(
        "passenger.html",
        train_number=train_number,
        fare=fare,
        cls=cls,
        seats=seats
    )

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
