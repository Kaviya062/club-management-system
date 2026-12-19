from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import check_password_hash
import os
import psycopg
from psycopg.rows import dict_row

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")

if not app.secret_key:
    app.secret_key = "temporary-development-key"

@app.route("/api/save-student", methods=["POST"])
def save_student():
    data = request.get_json()

    roll_no = data.get("roll_no")
    name = data.get("name")
    degree = data.get("degree")
    branch = data.get("branch")
    section = data.get("section")

    if not roll_no or not name:
        return jsonify({"message": "Missing student details"}), 400

    connection = get_db_connection()

    connection.execute("""
        INSERT INTO students (roll_no, name, degree, branch, section)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT(roll_no) DO UPDATE SET
            name = excluded.name,
            degree = excluded.degree,
            branch = excluded.branch,
            section = excluded.section
    """, (roll_no, name, degree, branch, section))

    connection.commit()
    connection.close()

    return jsonify({"message": "Student details saved successfully!"})
@app.route("/api/student/<roll_no>", methods=["GET"])
def get_student(roll_no):

    connection = get_db_connection()

    student = connection.execute("""
        SELECT roll_no, name, degree, branch, section
        FROM students
        WHERE roll_no = %s
    """, (roll_no,)).fetchone()

    connection.close()

    if student is None:
        return jsonify({"message": "Student not found"}), 404

    return jsonify(dict(student))

@app.route("/api/student-requests/<roll_no>", methods=["GET"])
def get_student_requests(roll_no):

    connection = get_db_connection()

    student_requests = connection.execute("""
        SELECT
            clubs.club_name,
            join_requests.status
        FROM join_requests
        JOIN clubs
        ON join_requests.club_id = clubs.club_id
        WHERE join_requests.roll_no = %s
    """, (roll_no,)).fetchall()

    connection.close()

    return jsonify([dict(request) for request in student_requests])

# Database connection function
def get_db_connection():
    connection = psycopg.connect(
        os.environ["DATABASE_URL"],
        row_factory=dict_row
    )
    return connection

# Student Dashboard
@app.route("/")
def home():
    return render_template("role-selection.html")
@app.route("/student")
def student_dashboard():
    return render_template("index.html")
@app.route("/test-db")
def test_db():
    connection = get_db_connection()

    tables = connection.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
    """).fetchall()

    connection.close()

    return str([table["table_name"] for table in tables])
@app.route("/api/clubs")
def get_clubs():
    connection = get_db_connection()

    clubs = connection.execute(
        "SELECT * FROM clubs"
    ).fetchall()

    connection.close()

    return [
        {
            "club_id": club["club_id"],
            "club_name": club["club_name"],
            "description": club["description"],
            "total_capacity": club["total_capacity"],
            "current_members": club["current_members"]
        }
        for club in clubs
    ]
@app.route("/api/join", methods=["POST"])
def join_club():

    data = request.get_json()

    roll_no = data.get("roll_no")
    club_id = data.get("club_id")

    if not roll_no or not club_id:
        return jsonify({"message": "Missing student or club details"}), 400

    connection = get_db_connection()

    try:
        connection.execute("""
            INSERT INTO join_requests (roll_no, club_id)
            VALUES (%s, %s)
        """, (roll_no, club_id))

        connection.commit()

        return jsonify({"message": "Join request submitted successfully!"})

    except psycopg.errors.UniqueViolation:
        return jsonify({"message": "You have already requested this club."}), 409

    finally:
        connection.close()
@app.route("/api/requests")
def get_requests():

    if "club_head_id" not in session:
        return jsonify({"error": "Unauthorized access"}), 401

    connection = get_db_connection()

    requests = connection.execute("""
        SELECT
            join_requests.request_id,
            join_requests.roll_no,
            join_requests.status,
            students.name AS student_name,
            clubs.club_name
        FROM join_requests
        LEFT JOIN students
        ON join_requests.roll_no = students.roll_no
        LEFT JOIN clubs
        ON join_requests.club_id = clubs.club_id
        WHERE join_requests.club_id = %s
    """, (session["assigned_club_id"],)).fetchall()

    connection.close()

    return jsonify([dict(r) for r in requests])

@app.route("/api/events", methods=["POST"])
def add_event():

    # Check Club Head login
    if "club_head_id" not in session:
        return jsonify({"message": "Unauthorized access"}), 401

    data = request.get_json()

    event_name = data.get("event_name")
    event_date = data.get("event_date")
    description = data.get("description")

    if not event_name or not event_date:
        return jsonify({
            "message": "Please fill in all event details"
        }), 400

    # Always use the Club Head's assigned club
    club_id = session["assigned_club_id"]

    connection = get_db_connection()

    try:
        connection.execute("""
            INSERT INTO events
            (event_name, event_date, description, club_id)
            VALUES (%s, %s, %s, %s)
        """, (event_name, event_date, description, club_id))

        connection.commit()

        return jsonify({
            "message": "Event added successfully!"
        })

    finally:
        connection.close()



@app.route("/api/events", methods=["GET"])
def get_events():

    connection = get_db_connection()

    if "club_head_id" in session:

        events = connection.execute("""
            SELECT
                events.event_id,
                events.event_name,
                events.event_date,
                events.description,
                clubs.club_name
            FROM events
            LEFT JOIN clubs
            ON events.club_id = clubs.club_id
            WHERE events.club_id = %s
        """, (session["assigned_club_id"],)).fetchall()

    else:

        events = connection.execute("""
            SELECT
                events.event_id,
                events.event_name,
                events.event_date,
                events.description,
                clubs.club_name
            FROM events
            LEFT JOIN clubs
            ON events.club_id = clubs.club_id
        """).fetchall()

    connection.close()

    return jsonify([dict(event) for event in events])


@app.route("/api/register-event", methods=["POST"])
def register_event():

    data = request.get_json()

    roll_no = data.get("roll_no")
    event_id = data.get("event_id")

    if not roll_no or not event_id:
        return jsonify({"message": "Missing student or event details"}), 400

    connection = get_db_connection()

    try:

        connection.execute("""
            INSERT INTO event_registrations (roll_no, event_id)
            VALUES (%s, %s)
        """, (roll_no, event_id))

        connection.commit()

        return jsonify({"message": "Event registration successful!"})

    except psycopg.errors.UniqueViolation:

        return jsonify({"message": "You have already registered for this event!"}), 409

    finally:
        connection.close()

@app.route("/api/student-event-registrations/<roll_no>", methods=["GET"])
def get_student_event_registrations(roll_no):

    connection = get_db_connection()

    registrations = connection.execute("""
        SELECT events.event_name
        FROM event_registrations
        JOIN events
        ON event_registrations.event_id = events.event_id
        WHERE event_registrations.roll_no = %s
    """, (roll_no,)).fetchall()

    connection.close()

    return jsonify([dict(registration) for registration in registrations])



@app.route("/api/event-registrations", methods=["GET"])
def get_event_registrations():

    # Check Club Head login
    if "club_head_id" not in session:
        return jsonify({"message": "Unauthorized access"}), 401

    connection = get_db_connection()

    registrations = connection.execute("""
        SELECT
            COALESCE(students.name, 'Student details unavailable') AS name,
            event_registrations.roll_no,
            events.event_name
        FROM event_registrations
        LEFT JOIN students
        ON event_registrations.roll_no = students.roll_no
        JOIN events
        ON event_registrations.event_id = events.event_id
        WHERE events.club_id = %s
    """, (session["assigned_club_id"],)).fetchall()

    connection.close()

    return jsonify([
        dict(registration) for registration in registrations
    ])




@app.route("/api/update-request/<int:request_id>", methods=["POST"])
def update_request(request_id):

    # Check Club Head login
    if "club_head_id" not in session:
        return jsonify({"message": "Unauthorized access"}), 401

    data = request.get_json()
    status = data.get("status")

    if status not in ["Accepted", "Declined"]:
        return jsonify({"message": "Invalid request status"}), 400

    connection = get_db_connection()

    try:
        # Find request belonging to this Club Head's club
        joining_request = connection.execute("""
            SELECT * FROM join_requests
            WHERE request_id = %s AND club_id = %s
        """, (
            request_id,
            session["assigned_club_id"]
        )).fetchone()

        if joining_request is None:
            return jsonify({"message": "Request not found"}), 404

        if joining_request["status"] != "Pending":
            return jsonify({"message": "This request has already been processed"}), 409

        # Check club vacancies before accepting
        if status == "Accepted":

            club = connection.execute("""
                SELECT * FROM clubs
                WHERE club_id = %s
            """, (session["assigned_club_id"],)).fetchone()

            if club["current_members"] >= club["total_capacity"]:
                return jsonify({"message": "This club is full"}), 409

            connection.execute("""
                UPDATE clubs
                SET current_members = current_members + 1
                WHERE club_id = %s
            """, (session["assigned_club_id"],))

        # Update request status
        connection.execute("""
            UPDATE join_requests
            SET status = %s
            WHERE request_id = %s AND club_id = %s
        """, (
            status,
            request_id,
            session["assigned_club_id"]
        ))

        connection.commit()

        return jsonify({
            "message": "Request status updated successfully!"
        })

    finally:
        connection.close()



# Club Head Login

@app.route("/club-head-login", methods=["GET", "POST"])
def club_head_login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]
        club_id = request.form["club_id"]
        connection = get_db_connection()

        club_head = connection.execute("""
            SELECT *
            FROM club_heads
            WHERE email = %s
        """, (email,)).fetchone()

        connection.close()

        if (
            club_head
            and check_password_hash(club_head["password_hash"], password)
            and club_head["club_id"] == int(club_id)
        ):

            session["club_head_id"] = club_head["head_id"]
            session["club_head_name"] = club_head["name"]
            session["assigned_club_id"] = club_head["club_id"]

            return redirect(url_for("select_club"))

        else:
            return render_template(
                "club-head-login.html",
                error="Invalid email, password, or Club ID!"
            )

    return render_template("club-head-login.html")
@app.route("/select-club")
def select_club():

    if "club_head_id" not in session:
        return redirect(url_for("club_head_login"))

    connection = get_db_connection()

    club = connection.execute("""
        SELECT *
        FROM clubs
        WHERE club_id = %s
    """, (session["assigned_club_id"],)).fetchone()

    connection.close()

    return render_template(
        "select-club.html",
        club=club
    )
# Club Head Dashboard
@app.route("/club-head")
def club_head():

    if "club_head_id" not in session:
        return redirect(url_for("club_head_login"))

    connection = get_db_connection()

    club = connection.execute("""
        SELECT *
        FROM clubs
        WHERE club_id = %s
    """, (session["assigned_club_id"],)).fetchone()

    connection.close()

    return render_template(
        "club-head.html",
        club=club
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/api/club-statistics")

def club_statistics():

    if "club_head_id" not in session:
        return jsonify({"message": "Unauthorized access"}), 401

    connection = get_db_connection()

    club = connection.execute("""
        SELECT club_id, club_name, current_members
        FROM clubs
        WHERE club_id = %s
    """, (session["assigned_club_id"],)).fetchone()

    connection.close()

    if club is None:
        return jsonify({"message": "Club not found"}), 404

    return jsonify({
        "logged_in_club_id": session["assigned_club_id"],
        "club_name": club["club_name"],
        "total_members": club["current_members"]
    })




if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)