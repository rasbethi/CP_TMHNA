import os
import warnings

from flask import Flask, render_template, request, redirect, url_for, session, flash

# Suppress harmless resource tracker warnings from multiprocessing libraries
warnings.filterwarnings('ignore', message='.*resource_tracker.*')

from controllers.vendor_controller import vendor_bp
from controllers.mapping_controller import mapping_bp
from controllers.financial_controller import financial_bp
from controllers.analytics_controller import analytics_bp


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get('SECRET_KEY', 'tmhna-dev-secret-key-change-in-production')

    # Register feature blueprints
    app.register_blueprint(vendor_bp)
    app.register_blueprint(mapping_bp)
    app.register_blueprint(financial_bp)
    app.register_blueprint(analytics_bp)

    # Dummy user database for three personas
    USERS = {
        'maya': {'password': 'demo', 'role': 'maya', 'name': 'Maya Patel', 'email': 'maya.patel@tmhna.com'},
        'liam': {'password': 'demo', 'role': 'liam', 'name': 'Liam Anderson', 'email': 'liam.anderson@raymond.com'},
        'ethan': {'password': 'demo', 'role': 'ethan', 'name': 'Ethan Roberts', 'email': 'ethan.roberts@tmh.com'},
    }

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            role = request.form.get("role", "")
            
            # Simple validation - just check if username exists and password is 'demo'
            if username in USERS and password == 'demo':
                # Set role from form or from user record
                selected_role = role if role else USERS[username]['role']
                session['user'] = username
                session['role'] = selected_role
                session['name'] = USERS[username]['name']
                session['email'] = USERS[username]['email']
                return redirect(url_for("home"))
            else:
                return redirect(url_for("login", error="Invalid credentials. Use username and password 'demo'"))
        
        # If already logged in, redirect to home
        if 'user' in session:
            return redirect(url_for("home"))
        
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/")
    def home():
        if 'user' not in session:
            return redirect(url_for("login"))
        return render_template("home.html")

    return app


if __name__ == "__main__":
    application = create_app()
    port = int(os.environ.get("PORT", 5001))
    application.run(host="0.0.0.0", port=port, debug=True)

