"""
CareerQuest – game engine
=========================

Pure functions that mutate a `User` based on actions taken in the app.
Keeping all gamification logic here keeps routes thin and testable, and
provides clean extension points for the planned future features
(AI mentor, leaderboards, multiplayer challenges, marketplace, etc.).
"""

import random
from datetime import datetime, timedelta
from models import (db, User, Task, UserProgress,
                    Achievement, UserAchievement)


# ---------------------------------------------------------------------------
# Motivational messages
# ---------------------------------------------------------------------------
MOTIVATIONAL_QUOTES = [
    "Great job! You're one step closer to becoming a {career}.",
    "Consistency beats talent. Keep going!",
    "Every expert was once a beginner. Look how far you've come.",
    "Skill compounds. That task just earned interest on your future.",
    "Small daily wins create big career breakthroughs.",
    "Your future self is already thanking you for this.",
    "Discipline today, freedom tomorrow. Keep stacking wins.",
    "Another mission cleared — momentum is on your side now.",
]


def motivational_message(user: User) -> str:
    career = user.career.name if user.career else "professional"
    return random.choice(MOTIVATIONAL_QUOTES).format(career=career)


# ---------------------------------------------------------------------------
# Streak handling
# ---------------------------------------------------------------------------
def update_streak(user: User) -> None:
    """Bump or reset streak based on `last_active` timestamp."""
    today = datetime.utcnow().date()
    last  = (user.last_active or datetime.utcnow()).date()
    delta = (today - last).days

    if delta == 0 and user.streak == 0:
        user.streak = 1
    elif delta == 1:
        user.streak += 1
    elif delta > 1:
        user.streak = 1
    # delta == 0 and streak > 0  ->  same day, no change

    user.last_active = datetime.utcnow()


# ---------------------------------------------------------------------------
# XP + levelling
# ---------------------------------------------------------------------------
def award_xp(user: User, amount: int) -> bool:
    """Add XP; return True if user levelled up."""
    user.xp += amount
    levelled_up = False
    # Allow multiple level-ups in one award
    while user.xp >= user.xp_needed:
        user.xp -= user.xp_needed
        user.level += 1
        levelled_up = True
    return levelled_up


# ---------------------------------------------------------------------------
# Task completion (main entry point)
# ---------------------------------------------------------------------------
def complete_task(user: User, task: Task) -> dict:
    """
    Mark a task complete for the user.
    Returns a dict describing what happened (used to show toast/notifications).
    """
    progress = UserProgress.query.filter_by(
        user_id=user.id, task_id=task.id
    ).first()

    if progress and progress.completed:
        return {"ok": False, "message": "Task already completed."}

    if not progress:
        progress = UserProgress(user_id=user.id, task_id=task.id)
        db.session.add(progress)

    progress.completed    = True
    progress.completed_at = datetime.utcnow()

    update_streak(user)
    levelled_up = award_xp(user, task.xp_reward)
    new_badges  = check_achievements(user)

    db.session.commit()

    return {
        "ok":          True,
        "xp_earned":   task.xp_reward,
        "new_level":   user.level if levelled_up else None,
        "level_title": user.level_title,
        "streak":      user.streak,
        "badges":      [b.title for b in new_badges],
        "message":     motivational_message(user),
    }


# ---------------------------------------------------------------------------
# Achievement checker
# ---------------------------------------------------------------------------
def check_achievements(user: User) -> list:
    """Scan all achievements; unlock any whose trigger condition is met."""
    completed_count = UserProgress.query.filter_by(
        user_id=user.id, completed=True
    ).count()

    stats = {
        "tasks_completed": completed_count,
        "xp":              user.xp + (user.level - 1) * 100,  # rough total xp
        "streak":          user.streak,
        "level":           user.level,
    }

    already_unlocked_ids = {
        ua.achievement_id for ua in user.achievements
    }

    newly_unlocked = []
    for ach in Achievement.query.all():
        if ach.id in already_unlocked_ids:
            continue
        if not ach.trigger_key or ach.trigger_value is None:
            continue
        if stats.get(ach.trigger_key, 0) >= ach.trigger_value:
            db.session.add(UserAchievement(
                user_id=user.id, achievement_id=ach.id
            ))
            newly_unlocked.append(ach)

    return newly_unlocked


# ---------------------------------------------------------------------------
# Daily missions generator
# ---------------------------------------------------------------------------
def daily_missions(user: User, limit: int = 3) -> list:
    """
    Pick up to `limit` uncompleted tasks at-or-below the user's current
    numeric level. Deterministic per day so the player sees the same
    missions all day, but a fresh set tomorrow.
    """
    if not user.career:
        return []

    candidate_tasks = (
        Task.query.join(Task.level)
        .filter(Task.level.has(career_id=user.selected_career_id))
        .filter(Task.level.has(position=user.level)
                | Task.level.has(position=max(1, user.level - 1)))
        .all()
    )

    done_ids = {
        p.task_id for p in user.progress if p.completed
    }
    pool = [t for t in candidate_tasks if t.id not in done_ids]

    # Deterministic shuffle seeded by user + today
    seed = f"{user.id}-{datetime.utcnow().date().isoformat()}"
    rnd  = random.Random(seed)
    rnd.shuffle(pool)
    return pool[:limit]
