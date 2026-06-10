"""
CareerQuest – database models
=============================

SQLAlchemy models that power the gamified career-growth platform.

Tables
------
User             – auth + game stats (level, xp, streak, selected career)
Career           – careers offered by the platform (Software Engineer, IAS, ...)
Level            – ordered milestones inside a career roadmap
Task             – atomic mission belonging to a level (study/build/project)
Achievement      – unlockable badges (First Task, 7-Day Streak, ...)
UserProgress     – many-to-many record of which user finished which task
UserAchievement  – many-to-many record of unlocked badges
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------
class User(db.Model, UserMixin):
    """A registered player."""

    __tablename__ = "users"

    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(80), nullable=False)
    email           = db.Column(db.String(120), unique=True, nullable=False)
    password_hash   = db.Column(db.String(255), nullable=False)

    # Game state ------------------------------------------------------------
    selected_career_id = db.Column(db.Integer, db.ForeignKey("careers.id"))
    level              = db.Column(db.Integer, default=1)        # numeric level
    xp                 = db.Column(db.Integer, default=0)        # total xp
    streak             = db.Column(db.Integer, default=0)        # consecutive days
    last_active        = db.Column(db.DateTime, default=datetime.utcnow)
    is_admin           = db.Column(db.Boolean, default=False)
    created_at         = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships ---------------------------------------------------------
    career       = db.relationship("Career", backref="users")
    progress     = db.relationship("UserProgress", backref="user",
                                   cascade="all, delete-orphan")
    achievements = db.relationship("UserAchievement", backref="user",
                                   cascade="all, delete-orphan")

    # Password helpers ------------------------------------------------------
    def set_password(self, raw: str) -> None:
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw: str) -> bool:
        return check_password_hash(self.password_hash, raw)

    # Game helpers ----------------------------------------------------------
    @property
    def xp_needed(self) -> int:
        """XP required to clear current numeric level (Level × 100)."""
        return self.level * 100

    @property
    def xp_progress_pct(self) -> int:
        """Percentage (0-100) of current level completed."""
        if self.xp_needed == 0:
            return 0
        return min(100, int((self.xp / self.xp_needed) * 100))

    @property
    def level_title(self) -> str:
        """Human-readable rank derived from numeric level."""
        ranks = ["Beginner", "Learner", "Explorer", "Builder",
                 "Developer", "Professional", "Expert"]
        idx = min(self.level - 1, len(ranks) - 1)
        return ranks[max(0, idx)]


# ---------------------------------------------------------------------------
# Career / Roadmap
# ---------------------------------------------------------------------------
class Career(db.Model):
    __tablename__ = "careers"

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(120), unique=True, nullable=False)
    tagline     = db.Column(db.String(255))
    description = db.Column(db.Text)
    icon        = db.Column(db.String(8), default="🎯")   # emoji icon
    color       = db.Column(db.String(16), default="#7c5cff")

    levels = db.relationship("Level", backref="career",
                             cascade="all, delete-orphan",
                             order_by="Level.position")


class Level(db.Model):
    __tablename__ = "levels"

    id         = db.Column(db.Integer, primary_key=True)
    career_id  = db.Column(db.Integer, db.ForeignKey("careers.id"), nullable=False)
    position   = db.Column(db.Integer, nullable=False)      # Level 1, 2, 3 ...
    title      = db.Column(db.String(120), nullable=False)
    summary    = db.Column(db.String(255))

    tasks = db.relationship("Task", backref="level",
                            cascade="all, delete-orphan",
                            order_by="Task.id")


class Task(db.Model):
    __tablename__ = "tasks"

    id              = db.Column(db.Integer, primary_key=True)
    level_id        = db.Column(db.Integer, db.ForeignKey("levels.id"), nullable=False)
    title           = db.Column(db.String(160), nullable=False)
    description     = db.Column(db.Text)
    xp_reward       = db.Column(db.Integer, default=20)
    task_type       = db.Column(db.String(20), default="mission")  # mission / project
    why_it_matters  = db.Column(db.Text)                           # benefit explanation
    real_skill      = db.Column(db.String(160))                    # skill it develops
    job_impact      = db.Column(db.String(255))                    # how it helps career


# ---------------------------------------------------------------------------
# Progress + Achievements
# ---------------------------------------------------------------------------
class UserProgress(db.Model):
    __tablename__ = "user_progress"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    task_id      = db.Column(db.Integer, db.ForeignKey("tasks.id"), nullable=False)
    completed    = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)

    task = db.relationship("Task")

    __table_args__ = (db.UniqueConstraint("user_id", "task_id"),)


class Achievement(db.Model):
    __tablename__ = "achievements"

    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.String(255))
    icon        = db.Column(db.String(8), default="🏆")
    # Trigger metadata (used by engine.check_achievements)
    trigger_key   = db.Column(db.String(40))   # e.g. "tasks_completed", "xp", "streak"
    trigger_value = db.Column(db.Integer)


class UserAchievement(db.Model):
    __tablename__ = "user_achievements"

    id             = db.Column(db.Integer, primary_key=True)
    user_id        = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    achievement_id = db.Column(db.Integer, db.ForeignKey("achievements.id"), nullable=False)
    unlocked_at    = db.Column(db.DateTime, default=datetime.utcnow)

    achievement = db.relationship("Achievement")

    __table_args__ = (db.UniqueConstraint("user_id", "achievement_id"),)
