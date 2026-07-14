import os

from flask import Flask, redirect, url_for
from flask_login import current_user

try:
    from .config import Config
    from .extensions import db, login_manager
    from .models import Booking, Trek, User
    from .routes.auth_routes import auth_bp
    from .routes.admin_routes import admin_bp
    from .routes.staff_routes import staff_bp
    from .routes.user_routes import user_bp
except ImportError:
    from config import Config
    from extensions import db, login_manager
    from models import Booking, Trek, User
    from routes.auth_routes import auth_bp
    from routes.admin_routes import admin_bp
    from routes.staff_routes import staff_bp
    from routes.user_routes import user_bp


def seed_database():
    db.create_all()

    admin = User.query.filter_by(email="admin@example.com").first()
    if not admin:
        admin = User(username="admin", email="admin@example.com", role="admin", approval_status="approved")
        admin.set_password("admin123")
        db.session.add(admin)

    legacy_staff = User.query.filter((User.email == "staff@example.com") | (User.username == "staff")).filter_by(role="staff").first()
    if legacy_staff:
        db.session.delete(legacy_staff)

    legacy_trek = Trek.query.filter_by(name="Snow Trail Trek").first()
    if legacy_trek:
        Booking.query.filter_by(trek_id=legacy_trek.id).delete()
        db.session.delete(legacy_trek)

    db.session.commit()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(user_bp)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            if current_user.role == "admin":
                return redirect(url_for("admin.dashboard"))
            if current_user.role == "staff":
                return redirect(url_for("staff.dashboard"))
            return redirect(url_for("user.dashboard"))
        return redirect(url_for("auth.login"))

    with app.app_context():
        seed_database()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
