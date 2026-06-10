"""
CareerQuest – seed data
=======================

Populates the SQLite DB with the 7 sample careers, their roadmap levels,
tasks (missions + projects), achievements, plus a demo user and admin.
Run via:  `python seed.py`   (or auto-runs the first time the DB is empty).
"""

from models import (db, User, Career, Level, Task, Achievement)


# ---------------------------------------------------------------------------
# Roadmap content
# ---------------------------------------------------------------------------
# Each career: (name, tagline, icon, color, [levels])
# Each level:  (title, summary, [tasks])
# Each task:   (title, type, xp, description, why, skill, job_impact)
ROADMAPS = [
    {
        "name": "Software Engineer",
        "tagline": "Build the products that power the modern world.",
        "icon": "💻",
        "color": "#7c5cff",
        "description": "Design, build and ship software systems used by millions.",
        "levels": [
            ("Foundations of the Web",
             "Master the language browsers speak.",
             [
                ("Learn HTML", "mission", 20,
                 "Build a personal bio page using semantic HTML tags.",
                 "HTML is the skeleton of every web product.",
                 "Semantic markup, accessibility basics",
                 "Required in 100% of front-end interviews."),
                ("Learn CSS", "mission", 25,
                 "Style your bio page using Flexbox and Grid.",
                 "CSS turns markup into experience.",
                 "Layout, responsive design",
                 "Hiring managers expect pixel-perfect work."),
             ]),
            ("Interactive Front-End",
             "Make pages think.",
             [
                ("Learn JavaScript", "mission", 30,
                 "Complete 10 small JS exercises on variables, loops, DOM.",
                 "JavaScript powers every modern UI.",
                 "Scripting, DOM manipulation",
                 "Top-3 most demanded language on LinkedIn."),
                ("Build Landing Page", "project", 60,
                 "Ship a responsive landing page for a fictional SaaS product.",
                 "Real projects beat tutorial fatigue.",
                 "Project scoping, deployment",
                 "Portfolio piece recruiters can click."),
             ]),
            ("Version Control & Identity",
             "Show your work to the world.",
             [
                ("Learn Git & GitHub", "mission", 25,
                 "Initialise a repo, push commits, open a PR.",
                 "Git is the lingua franca of engineering teams.",
                 "Collaboration, code history",
                 "Every job requires Git fluency."),
                ("Create Portfolio", "project", 80,
                 "Publish a developer portfolio listing 3+ projects.",
                 "Recruiters need proof, not promises.",
                 "Personal branding, deployment",
                 "Doubles interview-callback rate."),
             ]),
            ("Backend Engineering",
             "Power your apps from the server.",
             [
                ("Learn Backend", "mission", 35,
                 "Build a REST API in Flask/Express with 3 endpoints.",
                 "Front-end alone is half a product.",
                 "HTTP, routing, databases",
                 "Full-stack devs earn ~25% more."),
                ("Build CRUD Project", "project", 100,
                 "Ship a full CRUD app (e.g. notes, tasks) with auth.",
                 "CRUD is the bread-and-butter of real work.",
                 "Database design, auth, deployment",
                 "Most common technical-interview ask."),
             ]),
            ("Career Launch",
             "Land the role.",
             [
                ("Interview Preparation", "mission", 50,
                 "Solve 20 DSA problems and do 2 mock interviews.",
                 "Interview skill ≠ coding skill — train it.",
                 "Problem solving, communication",
                 "Directly converts to offers."),
                ("Full Stack Application", "project", 150,
                 "Build & deploy a full-stack app with users + DB.",
                 "Capstone project to prove production readiness.",
                 "End-to-end systems",
                 "Senior-level portfolio centerpiece."),
             ]),
        ],
    },
    {
        "name": "Data Scientist",
        "tagline": "Turn raw data into decisions.",
        "icon": "📊",
        "color": "#22d3ee",
        "description": "Combine statistics, code and storytelling to shape strategy.",
        "levels": [
            ("Python & Math Foundations", "Speak the language of data.", [
                ("Learn Python Basics", "mission", 25,
                 "Variables, lists, dicts, functions — write 10 small scripts.",
                 "Python is the #1 language for data work.",
                 "Programming fluency",
                 "Required in every DS job description."),
                ("Statistics Crash Course", "mission", 30,
                 "Cover mean/median/variance, distributions, hypothesis tests.",
                 "Stats prevents you from being fooled by data.",
                 "Statistical reasoning",
                 "Asked in nearly every DS interview."),
            ]),
            ("Data Wrangling", "Clean, shape, explore.", [
                ("Master Pandas", "mission", 35,
                 "Clean a messy CSV and produce a tidy DataFrame.",
                 "80% of DS work is wrangling.",
                 "ETL, data cleaning",
                 "Day-one skill on the job."),
                ("EDA Project", "project", 70,
                 "Run an EDA on a Kaggle dataset & write findings.",
                 "EDA reveals the real story in data.",
                 "Visualization, insight generation",
                 "Showcase analytical thinking."),
            ]),
            ("Modelling", "Predict the future.", [
                ("Learn Scikit-Learn", "mission", 40,
                 "Train regression and classification models on toy data.",
                 "Models are how data becomes decisions.",
                 "ML fundamentals",
                 "Core skill for ML-leaning DS roles."),
                ("Build Prediction Model", "project", 100,
                 "End-to-end model: data → model → evaluation → write-up.",
                 "Proves you can deliver real ML value.",
                 "Modelling pipeline",
                 "Portfolio piece for senior roles."),
            ]),
            ("Communication", "Make data persuasive.", [
                ("Dashboards with Plotly", "mission", 40,
                 "Build an interactive dashboard for your EDA project.",
                 "Insight that isn't shared has no value.",
                 "Visual storytelling",
                 "Stakeholder-facing skill."),
                ("SQL Mastery", "mission", 45,
                 "Solve 30 SQL problems on joins, windows, CTEs.",
                 "SQL is the universal data interface.",
                 "Database querying",
                 "Tested in 90% of DS interviews."),
            ]),
            ("Career Launch", "Land the offer.", [
                ("Capstone DS Project", "project", 150,
                 "Ship a public end-to-end DS project with notebook + dashboard.",
                 "Capstones close interviews.",
                 "Full DS workflow",
                 "Top portfolio asset."),
            ]),
        ],
    },
    {
        "name": "Machine Learning Engineer",
        "tagline": "Ship intelligence to production.",
        "icon": "🤖",
        "color": "#f472b6",
        "description": "Build, train and deploy ML systems at scale.",
        "levels": [
            ("ML Foundations", "Know the math + code.", [
                ("Linear Algebra Refresh", "mission", 30,
                 "Vectors, matrices, dot products — do 15 problems.",
                 "Math is the language of ML.",
                 "Mathematical reasoning",
                 "Pre-requisite for any ML role."),
                ("Python for ML", "mission", 30,
                 "Numpy + Pandas drills focused on ML workflows.",
                 "Efficient code = efficient experiments.",
                 "Vectorized programming",
                 "Job-ready skill."),
            ]),
            ("Classical ML", "Master the basics.", [
                ("Scikit-Learn End-to-End", "mission", 40,
                 "Train, evaluate and tune 3 classical algorithms.",
                 "Classical ML still wins many problems.",
                 "Modelling discipline",
                 "Strong interview foundation."),
                ("Kaggle Competition", "project", 100,
                 "Submit at least one Kaggle competition with a write-up.",
                 "Competitions force real evaluation rigor.",
                 "Benchmarking, iteration",
                 "Public signal of skill."),
            ]),
            ("Deep Learning", "Train the big nets.", [
                ("PyTorch Basics", "mission", 50,
                 "Train an MLP and a CNN on MNIST.",
                 "DL is essential for modern ML roles.",
                 "Neural network training",
                 "Required for FAANG-level roles."),
                ("Build NN Project", "project", 120,
                 "Pick a vision or NLP task and ship a trained model.",
                 "Practical DL beats lecture notes.",
                 "Model architecture",
                 "Portfolio differentiator."),
            ]),
            ("MLOps", "Make it production-grade.", [
                ("Model Deployment", "mission", 60,
                 "Wrap a model in a Flask/FastAPI endpoint.",
                 "Models that don't deploy don't pay.",
                 "MLOps, serving",
                 "What separates MLE from DS."),
                ("MLOps Pipeline Project", "project", 150,
                 "Build a training + serving pipeline with monitoring.",
                 "Production ML is a different sport.",
                 "Pipelines, observability",
                 "Senior MLE signal."),
            ]),
            ("Career Launch", "Land the role.", [
                ("System Design for ML", "mission", 60,
                 "Practice 5 ML system-design problems.",
                 "System design is the senior filter.",
                 "Architectural thinking",
                 "Required at L5+ roles."),
            ]),
        ],
    },
    {
        "name": "UI/UX Designer",
        "tagline": "Design products people love to use.",
        "icon": "🎨",
        "color": "#fb923c",
        "description": "Blend research, visual craft and product thinking.",
        "levels": [
            ("Design Fundamentals", "Train your eye.", [
                ("Color & Typography", "mission", 25,
                 "Pick 3 brands you love & document their type + color system.",
                 "Design fundamentals never go out of style.",
                 "Visual literacy",
                 "Spotted instantly in portfolios."),
                ("Layout & Hierarchy", "mission", 25,
                 "Recreate 3 dribbble shots focusing on layout.",
                 "Hierarchy guides the user's eye.",
                 "Composition",
                 "Daily skill on the job."),
            ]),
            ("Tooling", "Master Figma.", [
                ("Figma Crash Course", "mission", 30,
                 "Build 5 components with auto-layout & variants.",
                 "Figma is the industry standard.",
                 "Tool fluency",
                 "Required in every design job ad."),
                ("Design System Mini", "project", 80,
                 "Ship a mini design system: colors, type, buttons, forms.",
                 "Systems thinking is what seniors do.",
                 "Componentization",
                 "Strong portfolio piece."),
            ]),
            ("UX Research", "Design with evidence.", [
                ("User Interviews", "mission", 35,
                 "Conduct 3 user interviews & synthesize findings.",
                 "Great design solves real problems.",
                 "Research, empathy",
                 "Differentiates UX from pure UI."),
                ("Usability Test", "mission", 35,
                 "Run a 5-user test on an existing app & write a report.",
                 "Testing kills your darlings — in a good way.",
                 "Evaluative research",
                 "Senior-level expectation."),
            ]),
            ("Product Design", "End-to-end thinking.", [
                ("Redesign Project", "project", 100,
                 "Pick an app you use daily & redesign one flow.",
                 "Real redesigns prove product thinking.",
                 "Flow design, critique",
                 "Top portfolio piece."),
                ("Mobile App Concept", "project", 100,
                 "Design a 10-screen mobile app concept.",
                 "Shows you can carry a vision.",
                 "Mobile UX",
                 "Recruiters love full case studies."),
            ]),
            ("Career Launch", "Polish & ship.", [
                ("Case Study Writing", "mission", 50,
                 "Write 2 case studies for your portfolio.",
                 "Hiring managers read case studies, not screens.",
                 "Storytelling",
                 "Most underrated portfolio asset."),
            ]),
        ],
    },
    {
        "name": "Cyber Security Expert",
        "tagline": "Defend the digital frontier.",
        "icon": "🛡️",
        "color": "#34d399",
        "description": "Protect systems, networks and data from attack.",
        "levels": [
            ("Networking & OS", "Know what you defend.", [
                ("Networking Basics", "mission", 30,
                 "Cover OSI, TCP/IP, DNS, HTTP, NAT.",
                 "You can't secure what you don't understand.",
                 "Networking fluency",
                 "Asked in every security interview."),
                ("Linux Command Line", "mission", 30,
                 "Practice 30 Linux commands in a sandbox VM.",
                 "Most security tooling lives on Linux.",
                 "OS proficiency",
                 "Daily job skill."),
            ]),
            ("Security Fundamentals", "Threat models & crypto.", [
                ("CIA Triad & Threat Models", "mission", 30,
                 "Document a threat model for a sample web app.",
                 "Structured thinking beats hot takes.",
                 "Risk reasoning",
                 "Junior analyst skill."),
                ("Crypto Basics", "mission", 35,
                 "Cover hashing, symmetric & asymmetric encryption, TLS.",
                 "Crypto underpins all defenses.",
                 "Applied cryptography",
                 "Required for security+ certs."),
            ]),
            ("Offensive Security", "Think like the attacker.", [
                ("Solve 10 TryHackMe Rooms", "mission", 50,
                 "Complete 10 beginner rooms on TryHackMe.",
                 "Hands-on is non-negotiable in security.",
                 "Pen-test mindset",
                 "Recruiters check THM/HTB profiles."),
                ("CTF Write-Up", "project", 80,
                 "Pick a CTF challenge & publish a clean write-up.",
                 "Write-ups prove you understand, not just guess.",
                 "Communication, analysis",
                 "Strong portfolio signal."),
            ]),
            ("Defense", "Blue team craft.", [
                ("SIEM Lab", "mission", 50,
                 "Set up Splunk/ELK & ingest sample logs.",
                 "SOC analysts live in SIEMs.",
                 "Detection engineering",
                 "Entry-level SOC job skill."),
                ("Incident Response Drill", "project", 100,
                 "Walk through an IR scenario end-to-end with a report.",
                 "IR readiness is what gets you hired.",
                 "Forensics, IR process",
                 "Mid-level analyst expectation."),
            ]),
            ("Career Launch", "Certify & apply.", [
                ("Security+ Prep", "mission", 60,
                 "Complete a Security+ practice exam at ≥80%.",
                 "Certs open doors in security.",
                 "Standardized knowledge",
                 "Many jobs require Sec+ or equivalent."),
            ]),
        ],
    },
    {
        "name": "Chartered Accountant",
        "tagline": "Master the language of business.",
        "icon": "📒",
        "color": "#facc15",
        "description": "Audit, tax, finance and advisory at the highest level.",
        "levels": [
            ("Foundation", "Accounting basics.", [
                ("Accounting Principles", "mission", 25,
                 "Cover GAAP/IFRS basics, journal entries, ledgers.",
                 "Principles are the backbone of every entry.",
                 "Accounting literacy",
                 "Required from day one."),
                ("Business Mathematics", "mission", 25,
                 "Practice 30 problems on ratios, interest, discount.",
                 "Speed + accuracy win exams.",
                 "Quantitative skill",
                 "Used daily in practice."),
            ]),
            ("Intermediate", "Core CA subjects.", [
                ("Corporate Law Basics", "mission", 35,
                 "Read the Companies Act overview + 10 case summaries.",
                 "Law shapes every transaction.",
                 "Legal reasoning",
                 "Asked in audit interviews."),
                ("Cost & Management Accounting", "mission", 40,
                 "Solve 20 costing problems (marginal, standard, ABC).",
                 "Costing drives pricing & strategy.",
                 "Managerial analysis",
                 "Core for FP&A roles."),
            ]),
            ("Articleship Skills", "Hands-on craft.", [
                ("Excel for Finance", "mission", 40,
                 "Master VLOOKUP, pivot tables, what-if, dashboards.",
                 "Excel is the CA's universal tool.",
                 "Productivity",
                 "Tested in every Big-4 interview."),
                ("Tally / SAP Basics", "mission", 40,
                 "Record a month of transactions in Tally or SAP.",
                 "Software fluency speeds your articleship.",
                 "Tool proficiency",
                 "Differentiator on resume."),
            ]),
            ("Final", "Specialise.", [
                ("Direct Tax Practice", "mission", 50,
                 "Solve 20 income-tax computation problems.",
                 "Tax is a top-paying specialization.",
                 "Tax law application",
                 "Foundation for tax practice."),
                ("Audit Case Study", "project", 100,
                 "Walk through a sample audit engagement end-to-end.",
                 "Audit thinking = structured skepticism.",
                 "Audit methodology",
                 "Core skill in any firm."),
            ]),
            ("Career Launch", "Articles → offer.", [
                ("Interview Prep", "mission", 50,
                 "Practice 30 common CA interview questions out loud.",
                 "Confidence in interviews wins offers.",
                 "Communication",
                 "Directly leads to placements."),
            ]),
        ],
    },
    {
        "name": "IAS Officer",
        "tagline": "Serve the nation at the highest level.",
        "icon": "🏛️",
        "color": "#ef4444",
        "description": "Crack the UPSC Civil Services and lead public service.",
        "levels": [
            ("Foundation", "Build the base.", [
                ("NCERT Class 6–10", "mission", 30,
                 "Read NCERT history, geography, polity (6–10).",
                 "NCERTs are the bedrock of UPSC prep.",
                 "Conceptual base",
                 "Every topper recommends them."),
                ("Daily Newspaper Habit", "mission", 25,
                 "Read The Hindu / Indian Express daily & take notes.",
                 "Current affairs is half the battle.",
                 "Analytical reading",
                 "Critical for Prelims + Mains + Interview."),
            ]),
            ("Prelims Prep", "Crack the first wall.", [
                ("Polity (Laxmikanth)", "mission", 50,
                 "Complete Indian Polity by M. Laxmikanth + notes.",
                 "Polity is the highest-yield subject.",
                 "Constitutional knowledge",
                 "Heavily tested in Prelims & Mains."),
                ("Geography & Environment", "mission", 50,
                 "Cover physical, Indian & world geography + environment.",
                 "Geography overlaps with current affairs.",
                 "Spatial reasoning",
                 "20+ Prelims marks reliably."),
                ("Mock Test Series", "project", 100,
                 "Take & analyse 10 full-length Prelims mocks.",
                 "Mocks fix what books cannot.",
                 "Exam temperament",
                 "Strongest predictor of Prelims success."),
            ]),
            ("Mains Prep", "Master the pen.", [
                ("Essay Writing Practice", "mission", 60,
                 "Write 10 essays under timed conditions & get feedback.",
                 "Essay is high-yield and high-variance.",
                 "Structured writing",
                 "125-marks paper, ranks shift here."),
                ("Answer Writing (GS)", "mission", 60,
                 "Write 100 answers in 60 days across GS papers.",
                 "Daily practice builds Mains stamina.",
                 "Argumentation",
                 "The #1 differentiator of toppers."),
                ("Optional Subject Depth", "project", 120,
                 "Complete syllabus of one optional + 2 mock tests.",
                 "Optional can make or break your rank.",
                 "Subject mastery",
                 "Often decides final rank."),
            ]),
            ("Interview", "The personality test.", [
                ("DAF Preparation", "mission", 50,
                 "Prepare every line of your DAF with possible questions.",
                 "Interview panels probe the DAF deeply.",
                 "Self-awareness",
                 "Worth 275 marks."),
                ("Mock Interviews", "mission", 70,
                 "Sit through 5 mock interviews & take detailed feedback.",
                 "Mocks reveal blind spots.",
                 "Composure",
                 "Boosts interview score significantly."),
            ]),
            ("Career Launch", "Selected.", [
                ("Service & Cadre Research", "mission", 30,
                 "Research services & cadres to fill your preferences wisely.",
                 "Cadre choice shapes your entire career.",
                 "Strategic decision-making",
                 "Decides your posting & growth."),
            ]),
        ],
    },
]


# ---------------------------------------------------------------------------
# Achievements
# ---------------------------------------------------------------------------
ACHIEVEMENTS = [
    ("First Steps", "Complete your very first task.", "🌱", "tasks_completed", 1),
    ("Getting Serious", "Complete 5 tasks.",          "🔥", "tasks_completed", 5),
    ("Mission Machine", "Complete 15 tasks.",         "⚙️",  "tasks_completed", 15),
    ("Centurion",      "Complete 25 tasks.",          "💯", "tasks_completed", 25),
    ("XP Hunter",      "Earn 500 XP.",                "⚡", "xp",              500),
    ("1000 XP Earned", "Earn 1000 XP.",               "🏆", "xp",              1000),
    ("3-Day Streak",   "Stay active 3 days in a row.","📅", "streak",          3),
    ("7-Day Streak",   "Stay active 7 days in a row.","🗓️",  "streak",          7),
    ("Rising Star",    "Reach Level 3.",              "🌟", "level",           3),
    ("Pro Path",       "Reach Level 5.",              "🚀", "level",           5),
]


# ---------------------------------------------------------------------------
# Seeding entry point
# ---------------------------------------------------------------------------
def seed_all() -> None:
    """Idempotent seeder. Safe to call multiple times."""
    if Career.query.count() == 0:
        _seed_careers()
    if Achievement.query.count() == 0:
        _seed_achievements()
    if User.query.count() == 0:
        _seed_demo_users()
    db.session.commit()


def _seed_careers() -> None:
    for c in ROADMAPS:
        career = Career(
            name=c["name"], tagline=c["tagline"], icon=c["icon"],
            color=c["color"], description=c["description"],
        )
        db.session.add(career)
        db.session.flush()  # get career.id

        for pos, (lvl_title, lvl_summary, tasks) in enumerate(c["levels"], start=1):
            lvl = Level(career_id=career.id, position=pos,
                        title=lvl_title, summary=lvl_summary)
            db.session.add(lvl)
            db.session.flush()

            for (title, ttype, xp, desc, why, skill, job) in tasks:
                db.session.add(Task(
                    level_id=lvl.id, title=title, task_type=ttype,
                    xp_reward=xp, description=desc,
                    why_it_matters=why, real_skill=skill, job_impact=job,
                ))


def _seed_achievements() -> None:
    for (title, desc, icon, key, val) in ACHIEVEMENTS:
        db.session.add(Achievement(
            title=title, description=desc, icon=icon,
            trigger_key=key, trigger_value=val,
        ))


def _seed_demo_users() -> None:
    admin = User(name="Admin", email="admin@careerquest.app", is_admin=True)
    admin.set_password("admin123")
    db.session.add(admin)

    demo = User(name="Demo Player", email="demo@careerquest.app")
    demo.set_password("demo1234")
    db.session.add(demo)


if __name__ == "__main__":
    from app import create_app
    app = create_app()
    with app.app_context():
        db.create_all()
        seed_all()
        print("✅ Database seeded.")
