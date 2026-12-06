import os
import re
import secrets
import sqlite3
from datetime import date, datetime
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

import database

# Argon2 securely hashes new passwords.
password_hasher = PasswordHasher()


def hash_password(password):
    """Create a secure Argon2 hash for a password."""
    return password_hasher.hash(password)


def verify_password(password_hash, password):
    """Verify Argon2 hashes and support existing Werkzeug hashes."""
    if password_hash.startswith("$argon2"):
        try:
            return password_hasher.verify(password_hash, password)
        except (VerifyMismatchError, VerificationError):
            return False

    # Verify older Werkzeug hashes so existing accounts can still log in.
    return check_password_hash(password_hash, password)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
# Use the existing SQLite database for the application.
app.config["DATABASE"] = os.path.join(app.root_path, "dear_diary.db")

# Loads the secret key from the environment.
# A random fallback is provided for local development.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# Prevents JavaScript from accessing the session cookie.
app.config["SESSION_COOKIE_HTTPONLY"] = True

# Restricts the cookie to same-site requests.
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Enables secure cookies when the application is running over HTTPS.
# Keep False for local HTTP testing.
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("SESSION_COOKIE_SECURE", "False").lower() == "true"

# Sets an explicit maximum session lifetime of 30 minutes.
app.config["PERMANENT_SESSION_LIFETIME"] = 1800
# Protects all POST, PUT, PATCH and DELETE requests against CSRF attacks.
csrf = CSRFProtect(app)



USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,30}$")


# Validates the structure of email addresses to reject incorrectly formatted input.
EMAIL_RE = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)


# ---------- Helpers ----------


# Performs server-side validation of registration details.
# Checks username and email formats, rejects control characters,
# enforces password length limits and verifies password confirmation.
def validate_registration(username, email, password, confirm):
    # Convert missing values to empty strings so validation can handle them safely.
    username = (username or "").strip()
    email = (email or "").strip()
    password = password or ""
    confirm = confirm or ""

    errors = []

    # Only allow usernames between 3 and 30 characters using letters, numbers and underscores.
    if not USERNAME_RE.fullmatch(username):
        errors.append("Username must be 3–30 characters and contain only letters, numbers or underscores.")

    # Check the email's length, format and dot placement.
    local_part = email.partition("@")[0]
    if ( len(email) > 254 or len(local_part) > 64
            or not EMAIL_RE.fullmatch(email)
            or ".." in email or local_part.startswith(".")
            or local_part.endswith(".")):
            errors.append("Please enter a valid email address.")

    # Reject control characters that should not appear in registration fields.
    for value in (username, email, password, confirm):
        if any(ord(char) < 32 or ord(char) == 127 for char in value):
            errors.append("Input contains invalid characters.")
            break

    # Enforce a minimum and maximum password length.
    if not 8 <= len(password) <= 128:
        errors.append("Password must be between 8 and 128 characters.")

    # Make sure the confirmation matches the password.
    if password != confirm:
        errors.append("Passwords do not match.")

    return errors




# Validates diary entry data before it is saved.
# Checks required fields, title and content length, date format,
# allowed date range and unwanted control characters.
def validate_entry(title, entry_date, content):
    # Convert missing values to empty strings before checking them.
    title = title or ""
    entry_date = entry_date or ""
    content = content or ""

    errors = []

    # Require a title and limit its length.
    if not title.strip():
        errors.append("Entry title is required.")
    elif len(title) > 120:
        errors.append("Entry title cannot exceed 120 characters.")

    # Reject control characters in the title.
    if any(ord(char) < 32 or ord(char) == 127 for char in title):
        errors.append("Entry title contains invalid characters.")

    # Check that the date is valid and falls within the allowed range.
    try:
        parsed_date = date.fromisoformat(entry_date)
        if parsed_date < date(1900, 1, 1) or parsed_date > date.today():
            errors.append("Entry date must be between 1900 and today.")
    except (ValueError, TypeError):
        errors.append("Please enter a valid entry date.")

    # Require diary content and limit its length.
    if not content.strip():
        errors.append("Entry content is required.")
    elif len(content) > 20000:
        errors.append("Entry content cannot exceed 20,000 characters.")

    # Allow normal line breaks and tabs, but reject other control characters.
    if any(
            (ord(char) < 32 and char not in "\n\r\t") or ord(char) == 127
            for char in content
    ):
        errors.append("Entry content contains invalid characters.")

    return errors




@app.before_request
def load_user():
    g.user = None

    user_id = session.get("user_id")

    if user_id is not None:
        # Retrieve the time of the user's last activity.
        last_activity = session.get("last_activity")

        # End the session if the user has been inactive for 30 minutes.
        if last_activity is None:
            session.clear()
            return

        # Calculate how long the user has been inactive.
        inactive_time = datetime.now().timestamp() - last_activity

        # Clear the session after 30 minutes of inactivity.
        if inactive_time > 1800:
            session.clear()
            return

        # Retrieve the user and their active server-side session token.
        # The token is checked on every request to prevent reuse of invalidated sessions.
        user = database.get_db().execute(
            """
            SELECT u.id, u.username, u.email, u.role, u.is_active,
                   s.session_token
            FROM users u
                     LEFT JOIN user_sessions s ON s.user_id = u.id
            WHERE u.id = ?
            """,
            (user_id,)
        ).fetchone()

        # Reject missing, disabled, or invalidated sessions.
        # compare_digest performs a timing-safe comparison of the session tokens.
        if (
                user is None
                or not user["is_active"]
                or not user["session_token"]
                or not secrets.compare_digest(
            user["session_token"],
            session.get("session_token", "")
        )
        ):
            session.clear()
        else:
            g.user = user

            # Refresh the last activity time after a valid request.
            session["last_activity"] = datetime.now().timestamp()


@app.after_request
def add_security_headers(response):
    """Add HTTP security headers to every application response."""

    # Prevent browsers from interpreting files as a different MIME type.
    response.headers["X-Content-Type-Options"] = "nosniff"

    # Prevent the application from being embedded in frames on other sites.
    response.headers["X-Frame-Options"] = "SAMEORIGIN"

    # Control how much referrer information the browser shares.
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    # Restrict scripts and other resources to the application's own origin.
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "frame-ancestors 'self'; "
        "form-action 'self'"
    )

    return response



def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in to continue.", "info")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        # SECURITY TODO: Review role-based access control for administrator routes.
        if g.user["role"] != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def get_own_entry(entry_id):
    # SECURITY TODO: Review authorisation - confirm users can only access their own entries.
    entry = database.get_db().execute(
        "SELECT * FROM entries WHERE id = ? AND user_id = ?",
        (entry_id, g.user["id"])).fetchone()
    if entry is None:
        abort(404)
    return entry


@app.template_filter("prettydate")
def prettydate(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%d %B %Y")
    except (ValueError, TypeError):
        return value


# ---------- Public / auth routes ----------

@app.route("/")
def index():
    if g.user:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("dashboard"))
    form = {}
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        form = {"username": username, "email": email}


        errors = validate_registration(username, email, password, confirm)
        if not errors:
            db = database.get_db()
            try:
                # New accounts are always regular users; role is never read from the form.
                db.execute(
                    "INSERT INTO users (username, email, password_hash, role) "
                    "VALUES (?, ?, ?, 'user')",
                    (username, email, hash_password(password)))
                db.commit()
            except sqlite3.IntegrityError:
                errors.append("That username or email is already registered.")
        if errors:
            for e in errors:
                flash(e, "error")
        else:
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html", form=form)



@app.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = database.get_db().execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if user and user["is_active"] and verify_password(user["password_hash"], password):
            # Clears any previous session data to prevent session fixation.
            session.clear()

            # Generates a cryptographically secure token for this login session.
            session_token = secrets.token_hex(32)

            # Saves the new token on the server.
            # This replaces any previous token for the user, invalidating older sessions.
            db = database.get_db()
            db.execute(
                """
                INSERT INTO user_sessions (user_id, session_token)
                VALUES (?, ?)
                    ON CONFLICT(user_id)
                DO UPDATE SET session_token = excluded.session_token
                """,
                (user["id"], session_token)
            )
            db.commit()

            # Stores the authenticated user's ID and matching token in the signed session cookie.
            session["user_id"] = user["id"]
            session["session_token"] = session_token
            session["last_activity"] = datetime.now().timestamp()
            session.permanent = True

            flash("Welcome back!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("login.html")



@app.route("/logout", methods=["POST"])
@login_required
def logout():
    db = database.get_db()

    # Deletes the server-side session token so the current session cookie can no longer authenticate.
    db.execute(
        "DELETE FROM user_sessions WHERE user_id = ?",
        (g.user["id"],)
    )
    db.commit()

    # Clears the browser's session data after invalidating the server-side token.
    session.clear()

    flash("You have been logged out.", "info")
    return redirect(url_for("index"))



# ---------- Diary routes ----------
# Displays the logged-in user's diary entries and validates search input.
# Limits search queries to 100 characters and uses parameterised SQL
# queries to prevent SQL injection and restrict results to the current user.
@app.route("/dashboard")
@login_required
def dashboard():
    q = request.args.get("q", "").strip()

    if len(q) > 100:
        abort(400, description="Search query cannot exceed 100 characters.")

    db = database.get_db()
    if q:
        like = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        entries = db.execute(
            "SELECT * FROM entries WHERE user_id = ? "
            "AND (title LIKE ? ESCAPE '\\' OR content LIKE ? ESCAPE '\\') "
            "ORDER BY entry_date DESC, id DESC",
            (g.user["id"], like, like)).fetchall()
    else:
        entries = db.execute(
            "SELECT * FROM entries WHERE user_id = ? ORDER BY entry_date DESC, id DESC",
            (g.user["id"],)).fetchall()
    return render_template("dashboard.html", entries=entries, q=q)


@app.route("/entries/new", methods=["GET", "POST"])
@login_required
def new_entry():
    form = {"title": "", "entry_date": date.today().isoformat(), "content": ""}
    if request.method == "POST":
        form = {
            "title": request.form.get("title", "").strip(),
            "entry_date": request.form.get("entry_date", "").strip(),
            "content": request.form.get("content", "").strip(),
        }
        errors = validate_entry(**form)
        if errors:
            for e in errors:
                flash(e, "error")
        else:
            db = database.get_db()
            db.execute(
                "INSERT INTO entries (user_id, title, entry_date, content) VALUES (?, ?, ?, ?)",
                (g.user["id"], form["title"], form["entry_date"], form["content"]))
            db.commit()
            flash("Entry saved.", "success")
            return redirect(url_for("dashboard"))
    return render_template("entry_form.html", form=form, mode="new")


@app.route("/entries/<int:entry_id>")
@login_required
def view_entry(entry_id):
    return render_template("entry_view.html", entry=get_own_entry(entry_id))


@app.route("/entries/<int:entry_id>/edit", methods=["GET", "POST"])
@login_required
def edit_entry(entry_id):
    entry = get_own_entry(entry_id)
    form = {"title": entry["title"], "entry_date": entry["entry_date"],
            "content": entry["content"]}
    if request.method == "POST":
        form = {
            "title": request.form.get("title", "").strip(),
            "entry_date": request.form.get("entry_date", "").strip(),
            "content": request.form.get("content", "").strip(),
        }
        errors = validate_entry(**form)
        if errors:
            for e in errors:
                flash(e, "error")
        else:
            db = database.get_db()
            db.execute(
                "UPDATE entries SET title = ?, entry_date = ?, content = ?, "
                "updated_at = CURRENT_TIMESTAMP WHERE id = ? AND user_id = ?",
                (form["title"], form["entry_date"], form["content"], entry_id, g.user["id"]))
            db.commit()
            flash("Entry updated.", "success")
            return redirect(url_for("view_entry", entry_id=entry_id))
    return render_template("entry_form.html", form=form, mode="edit", entry=entry)


@app.route("/entries/<int:entry_id>/delete", methods=["POST"])
@login_required
def delete_entry(entry_id):
    get_own_entry(entry_id)
    db = database.get_db()
    db.execute("DELETE FROM entries WHERE id = ? AND user_id = ?", (entry_id, g.user["id"]))
    db.commit()
    flash("Entry deleted.", "info")
    return redirect(url_for("dashboard"))


# ---------- Admin routes ----------

@app.route("/admin")
@admin_required
def admin_dashboard():
    db = database.get_db()
    stats = {
        "users": db.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        "entries": db.execute("SELECT COUNT(*) FROM entries").fetchone()[0],
        "admins": db.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'").fetchone()[0],
    }
    users = db.execute(
        "SELECT u.id, u.username, u.email, u.role, u.is_active, u.created_at, "
        "COUNT(e.id) AS entry_count FROM users u "
        "LEFT JOIN entries e ON e.user_id = u.id GROUP BY u.id ORDER BY u.id").fetchall()
    return render_template("admin.html", stats=stats, users=users)


def get_managed_user(user_id):
    user = database.get_db().execute(
        "SELECT id, username, role, is_active FROM users WHERE id = ?", (user_id,)).fetchone()
    if user is None:
        abort(404)
    if user["id"] == g.user["id"]:
        flash("You cannot change your own account here.", "error")
        return None
    return user


@app.route("/admin/users/<int:user_id>/toggle-active", methods=["POST"])
@admin_required
def admin_toggle_active(user_id):
    user = get_managed_user(user_id)
    if user:
        db = database.get_db()
        db.execute("UPDATE users SET is_active = ? WHERE id = ?",
                   (0 if user["is_active"] else 1, user_id))
        db.commit()
        flash(f"Updated status for {user['username']}.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/users/<int:user_id>/toggle-role", methods=["POST"])
@admin_required
def admin_toggle_role(user_id):
    user = get_managed_user(user_id)
    if user:
        db = database.get_db()

        # Prevent removing the last administrator.
        if user["role"] == "admin":
            admin_count = db.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'admin'"
            ).fetchone()[0]

            if admin_count <= 1:
                flash("You cannot remove the last administrator.", "error")
                return redirect(url_for("admin_dashboard"))

        new_role = "user" if user["role"] == "admin" else "admin"
        db.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, user_id))
        db.commit()
        flash(f"{user['username']} is now a {new_role}.", "success")

    return redirect(url_for("admin_dashboard"))


@app.route("/admin/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def admin_delete_user(user_id):
    user = get_managed_user(user_id)
    if user:
        db = database.get_db()

        # Prevent deleting the last administrator.
        if user["role"] == "admin":
            admin_count = db.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'admin'"
            ).fetchone()[0]

            if admin_count <= 1:
                flash("You cannot delete the last administrator.", "error")
                return redirect(url_for("admin_dashboard"))

        db.execute("DELETE FROM users WHERE id = ?", (user_id,))
        db.commit()
        flash(f"Deleted user {user['username']} and their entries.", "info")

    return redirect(url_for("admin_dashboard"))


@app.errorhandler(403)
def forbidden(e):
    return render_template("error.html", code=403, message="You don't have access to this page."), 403


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, message="We couldn't find that page."), 404

@app.errorhandler(400)
def bad_request(e):
    # Displays a consistent error page when the request contains invalid input.
    return render_template(
        "error.html",
        code=400,
        message="Your request contains invalid information."
    ), 400


@app.errorhandler(413)
def request_too_large(e):
    # Rejects requests that exceed the configured 256 KB size limit.
    return render_template(
        "error.html",
        code=413,
        message="Your submission is too large."
    ), 413


if __name__ == "__main__":
    database.init_app(app)
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
