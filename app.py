"""
CareerQuest – Flask application factory + routes
================================================

Run:
    python app.py            # starts on http://0.0.0.0:3000

Routes
------
/                       landing page
/register, /login, /logout
/careers                pick a career (post-signup)
/dashboard              main game dashboard
/roadmap                full career roadmap
/missions               daily missions
/achievements           badges grid
/api/complete_task/<id> POST – mark a task complete
/admin                  admin panel (admin users only)
"""

import os
from datetime import datetime
from functools import wraps

from flask import (Flask, render_template, request, redirect, url_for,
                   flash, jsonify, abort)
from flask_login import (LoginManager, login_user, logout_user,
                         login_required, current_user)

from models import (db, User, Career, Level, Task,
                    UserProgress, Achievement, UserAchievement)
import engine


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------
def create_app() -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    app.config.update(
        SECRET_KEY="change-me-in-production",
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{os.path.join(app.instance_path, 'careerquest.db')}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        # --- cookie settings so login works inside the embedded preview iframe.
        # SameSite=None requires Secure=True; the preview is served over HTTPS.
        SESSION_COOKIE_SAMESITE="None",
        SESSION_COOKIE_SECURE=True,
        REMEMBER_COOKIE_SAMESITE="None",
        REMEMBER_COOKIE_SECURE=True,
    )

    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = "login"
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(uid):
        return db.session.get(User, int(uid))

    with app.app_context():
        db.create_all()
        from seed import seed_all
        seed_all()

    _register_routes(app)
    return app


# ---------------------------------------------------------------------------
# Decorators
# ---------------------------------------------------------------------------
def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
def _register_routes(app: Flask) -> None:

    # ---------- public ----------
    @app.route("/")
    def index():
        careers = Career.query.all()
        return render_template("index.html", careers=careers)

    # ---------- auth ----------
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name     = request.form["name"].strip()
            email    = request.form["email"].strip().lower()
            password = request.form["password"]

            if User.query.filter_by(email=email).first():
                flash("That email is already registered.", "error")
                return redirect(url_for("register"))

            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Welcome to CareerQuest! Pick your career to begin.", "success")
            return redirect(url_for("careers"))

        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email    = request.form["email"].strip().lower()
            password = request.form["password"]
            user = User.query.filter_by(email=email).first()
            if user and user.check_password(password):
                login_user(user)
                return redirect(url_for("dashboard"))
            flash("Invalid email or password.", "error")
        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("index"))

    # ---------- career selection ----------
    @app.route("/careers", methods=["GET", "POST"])
    @login_required
    def careers():
        if request.method == "POST":
            cid = int(request.form["career_id"])
            current_user.selected_career_id = cid
            current_user.level = 1
            current_user.xp = 0
            db.session.commit()
            flash("Career selected. Time to level up!", "success")
            return redirect(url_for("dashboard"))

        all_careers = Career.query.all()
        return render_template("careers.html", careers=all_careers)

    # ---------- dashboard ----------
    @app.route("/dashboard")
    @login_required
    def dashboard():
        if not current_user.selected_career_id:
            return redirect(url_for("careers"))

        completed = (UserProgress.query
                     .filter_by(user_id=current_user.id, completed=True)
                     .count())

        total_tasks = (Task.query.join(Level)
                       .filter(Level.career_id == current_user.selected_career_id)
                       .count())

        missions = engine.daily_missions(current_user, limit=3)
        badges   = (UserAchievement.query
                    .filter_by(user_id=current_user.id)
                    .order_by(UserAchievement.unlocked_at.desc())
                    .limit(4).all())

        return render_template(
            "dashboard.html",
            completed=completed,
            total_tasks=total_tasks,
            remaining=max(0, total_tasks - completed),
            missions=missions,
            recent_badges=badges,
        )

    # ---------- roadmap ----------
    @app.route("/roadmap")
    @login_required
    def roadmap():
        if not current_user.selected_career_id:
            return redirect(url_for("careers"))

        career = current_user.career
        done_ids = {p.task_id for p in current_user.progress if p.completed}
        return render_template("roadmap.html", career=career, done_ids=done_ids)

    # ---------- missions ----------
    @app.route("/missions")
    @login_required
    def missions():
        if not current_user.selected_career_id:
            return redirect(url_for("careers"))
        tasks = engine.daily_missions(current_user, limit=6)
        return render_template("missions.html", tasks=tasks)

    # ---------- achievements ----------
    @app.route("/achievements")
    @login_required
    def achievements():
        unlocked_ids = {ua.achievement_id for ua in current_user.achievements}
        all_badges   = Achievement.query.all()
        return render_template("achievements.html",
                               badges=all_badges,
                               unlocked_ids=unlocked_ids)

    # ---------- task completion API ----------
    @app.route("/api/complete_task/<int:task_id>", methods=["POST"])
    @login_required
    def complete_task_api(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return jsonify({"ok": False, "message": "Task not found."}), 404
        result = engine.complete_task(current_user, task)
        return jsonify(result)

    # ---------- admin ----------
    @app.route("/admin")
    @admin_required
    def admin():
        stats = {
            "users":        User.query.count(),
            "careers":      Career.query.count(),
            "tasks":        Task.query.count(),
            "achievements": Achievement.query.count(),
            "completions":  UserProgress.query.filter_by(completed=True).count(),
        }
        users   = User.query.order_by(User.xp.desc()).limit(20).all()
        careers = Career.query.all()
        return render_template("admin.html",
                               stats=stats, users=users, careers=careers)

    @app.route("/admin/career/add", methods=["POST"])
    @admin_required
    def admin_add_career():
        c = Career(
            name=request.form["name"],
            tagline=request.form.get("tagline", ""),
            icon=request.form.get("icon", "🎯"),
            color=request.form.get("color", "#7c5cff"),
            description=request.form.get("description", ""),
        )
        db.session.add(c); db.session.commit()
        flash("Career added.", "success")
        return redirect(url_for("admin"))

    @app.route("/admin/level/add", methods=["POST"])
    @admin_required
    def admin_add_level():
        career_id = int(request.form["career_id"])
        pos = (Level.query.filter_by(career_id=career_id).count() or 0) + 1
        lvl = Level(career_id=career_id, position=pos,
                    title=request.form["title"],
                    summary=request.form.get("summary", ""))
        db.session.add(lvl); db.session.commit()
        flash("Level added.", "success")
        return redirect(url_for("admin"))

    @app.route("/admin/task/add", methods=["POST"])
    @admin_required
    def admin_add_task():
        t = Task(
            level_id=int(request.form["level_id"]),
            title=request.form["title"],
            description=request.form.get("description", ""),
            xp_reward=int(request.form.get("xp_reward", 20)),
            task_type=request.form.get("task_type", "mission"),
            why_it_matters=request.form.get("why_it_matters", ""),
            real_skill=request.form.get("real_skill", ""),
            job_impact=request.form.get("job_impact", ""),
        )
        db.session.add(t); db.session.commit()
        flash("Task added.", "success")
        return redirect(url_for("admin"))

    # ---------- context processors ----------
    @app.context_processor
    def inject_globals():
        return {"now": datetime.utcnow()}

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("error.html",
                               code=403,
                               message="You do not have access to this page."), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html",
                               code=404,
                               message="Page not found."), 404


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=False)
