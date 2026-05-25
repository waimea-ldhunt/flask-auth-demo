#===========================================================
# APP NAME HERE
# By YOUR NAME HERE
#===========================================================

from flask import Flask, request, session, render_template, flash, redirect, send_file, make_response
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from os import getenv
from io import BytesIO
import html
from app.helpers import *


# Create the app
app = Flask(__name__)

print(generate_password_hash("password123"))


#===========================================================
# App Routes Handlers
#===========================================================

#-----------------------------------------------------------
# Welcome page
#-----------------------------------------------------------
@app.get("/")
def show_welcome():
    return render_template("pages/welcome.jinja")

#-----------------------------------------------------------
# Signup page
#-----------------------------------------------------------
@app.get("/user/new")
def show_signup_form():
    return render_template("pages/user_form.jinja")

#-----------------------------------------------------------
# Handle user signup
#-----------------------------------------------------------
@app.post("/user")
def process_new_user():

    forename = request.form.get('forename',  '').strip()
    surname = request.form.get('surname',  '').strip()
    username = request.form.get('username', '').strip().lower()
    password = request.form.get('password', '').strip()

    with connect_db() as db:
        sql = "SELECT id FROM users WHERE username=?"
        params = (username,)
        user = db.execute(sql, params).fetchone()

        if user:
            flash(f"Username '{username}' already exists!","error")
            return redirect("/user/new")
        
        password_hash = generate_password_hash(password)

        sql = """
            INSERT INTO users (forename, surname, username, password_hash)
            VALUES (?, ?, ?, ?)
        """
        params = (forename, surname, username, password_hash)
        db.execute(sql, params)

        flash("Account created. Please log in.","success")
        return redirect("/")

#-----------------------------------------------------------
# Login page
#-----------------------------------------------------------
@app.get("/login")
def show_login_form():
    return render_template("pages/login.jinja")

#-----------------------------------------------------------
# Handle user Login
#-----------------------------------------------------------
@app.post("/login/request")
def process_login():
    
    username = request.form.get('username', '').strip().lower()
    password = request.form.get('password', '').strip()

    with connect_db() as db:
        sql = """
            SELECT id, forename, surname, password_hash, is_admin
            FROM users
            WHERE username=?
        """
        params = (username,)
        user = db.execute(sql, params).fetchone()

        if not user:
            flash(f"Unknown User", "error")
            return redirect("/login")

        if not check_password_hash(user["password_hash"], password):
            flash(f"Incorrect Password", "error")
            return redirect("/login")

        session["logged_in"] = True
        session["user"] = {
            "id": user["id"],
            "username": username,
            "forename": user["forename"],
            "surname":  user["surname"],
            "is_admin": user["is_admin"]
        }

        flash("Login Successful", "success")
        return redirect("/")


@app.get("/logout")
@login_required
def logout_admin():
    session.clear()
    flash(f"You have been logged out", "success")
    return redirect("/")

#-----------------------------------------------------------
# Creature list page - Show all the creatures
#-----------------------------------------------------------
@app.get("/messages")
@login_required
def show_all_creatures():
    with connect_db() as db:
        sql = """
            SELECT messages.id, messages.title, messages.body, users.username, users.is_admin
            FROM messages
            INNER JOIN users ON messages.user_id=users.id
        """
        params = ()
        messages = db.execute(sql, params).fetchall()

        return render_template("pages/messages.jinja", messages=messages)

@app.post("/post/new")
@login_required
def create_post():
    title = request.form.get('title', '').strip()
    body = request.form.get('body', '').strip()

    with connect_db() as db:
        sql = """
            INSERT INTO messages (user_id, title, body)
            VALUES (?, ?, ?)
        """
        params = (session.get('user')["id"], title, body)
        db.execute(sql, params)

        flash("Message Posted.","success")
        return redirect("/messages")

@app.get("/post/<int:id>/edit")
@login_required
def edit_post(id):
    with connect_db() as db:
        sql = """
            SELECT id, user_id, title, body
            FROM messages
            WHERE id=?
        """
        params = (id,)
        post = db.execute(sql, params).fetchone()

        if post["user_id"] == session.get("user")["id"] or session.get("user")["is_admin"] == 1:
            return render_template("pages/post.jinja", post=post)
        else:
            flash("Invalid Route","error")
            return redirect("/messages")
    
@app.post("/post/<int:id>/update")
@login_required
def update_post(id):

    title = request.form.get('title', '').strip()
    body = request.form.get('body', '').strip()

    with connect_db() as db:
        sql = """
            UPDATE messages
            SET title=?, body=?
            where id=?
        """
        params = (title, body, id)
        db.execute(sql, params)
        
        flash("Post Updated.","success")
        return redirect("/messages")
    
@app.get("/post/<int:id>/delete")
def delete_post(id):
    with connect_db() as db:
        sql = """
            SELECT user_id
            FROM messages
            WHERE id=?
        """
        params = (id,)
        post = db.execute(sql, params).fetchone()
        if post["user_id"] == session.get("user")["id"] or session.get("user")["is_admin"] == 1:
            

            sql = """
                DELETE FROM messages
                WHERE id=?
            """
            params = (id,)
            db.execute(sql, params)

            flash("Post Deleted.","success")
            return redirect("/messages")
        else :
            flash("Invalid Route","error")
            return redirect("/messages")

@app.get("/users")
@login_required
def show_users():
    if session.get("user")["is_admin"] == 1:
        with connect_db() as db:
            sql = """
            SELECT id, username, forename, surname, is_admin
            FROM users
        """
        params = ()
        users = db.execute(sql, params).fetchall()

        return render_template("pages/users.jinja", users=users)

    else:
        flash("Invalid Route","error")
        return redirect("/")

@app.post("/user/<int:id>/permissions/update")
@login_required
def update_user_permissions(id):
    admin = request.form.get("admin")

    with connect_db() as db:
        if admin == "on":
            sql = """
                UPDATE users
                SET is_admin=1
                where id=?
            """
            params = (id,)
        else:
            sql = """
                UPDATE users
                SET is_admin=0
                where id=?
            """
            params = (id,)
        db.execute(sql,params)
        return redirect("/users")

#-----------------------------------------------------------
# Help page - Show some help
#-----------------------------------------------------------
@app.get("/help")
@login_required
def show_help():

    flash("Flash test message")
    flash("Flash test message with a longer bit of text")
    flash("Success test message", "success")
    flash("Error test message", "error")

    return render_template("pages/help.jinja")


#===========================================================
# Configure the app
#===========================================================
load_dotenv()
app.config.from_prefixed_env()
init_logging(app)
init_text_filters(app)
init_date_filters(app)
init_error_handlers(app)
init_database()
register_commands(app)

