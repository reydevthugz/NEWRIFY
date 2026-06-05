# NEWRIFY

**News credibility verification platform** — a Python desktop application that analyzes news text and source URLs using machine learning, source reputation scoring, and a layered MVC architecture backed by MySQL.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Prerequisites and Setup](#prerequisites-and-setup)
3. [Architecture](#architecture)
4. [Folder and File Guide](#folder-and-file-guide)
5. [Demonstration Guide](#demonstration-guide)
6. [Technical Questions and Answers](#technical-questions-and-answers)
7. [Troubleshooting](#troubleshooting)
8. [Project Tree](#project-tree)

---

## Project Overview

NEWRIFY helps users evaluate whether news content is likely real or fake by combining:

- **Text analysis** — five scikit-learn classifiers trained on TF-IDF features
- **Source credibility** — domain reputation lookup and optional URL-based scoring
- **User management** — login, signup, roles (user / admin), and analysis history
- **News feed** — fetch headlines (NewsAPI or sample data) and auto-analyze pending articles
- **Export** — PDF and CSV reports of analysis history

| Item | Value |
|------|-------|
| **UI framework** | [Flet](https://flet.dev/) (Python desktop) |
| **Database** | MySQL (database name: `NEWRIFY`) |
| **ML stack** | scikit-learn, joblib, pandas |
| **Default admin** | Username: `admin` — Password: `admin123` |

---

## Prerequisites and Setup

### Requirements

- Python 3.10+ (recommended)
- MySQL server (e.g. [Laragon](https://laragon.org/) on Windows)
- Git (optional, for cloning)

### 1. Create the MySQL database

Create a database named `NEWRIFY` in MySQL. The app creates tables automatically on first run.

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=NEWRIFY
```

Adjust values to match your MySQL installation.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Key packages: `flet`, `scikit-learn`, `mysql-connector-python`, `python-dotenv`, `reportlab`, `pandas`, `joblib`. Optional: `newsapi-python`, `kaggle`.

### 4. Run the application

```bash
python main.py
```

On startup the app connects to MySQL, ensures tables exist, seeds the default admin account, and loads ML models in a background thread.

### 5. Optional smoke test

Build all views without a full interactive session:

```bash
# Windows PowerShell
$env:NEWRIFY_SMOKE_TEST="1"; python main.py

# Linux / macOS
NEWRIFY_SMOKE_TEST=1 python main.py
```

---

## Architecture

```mermaid
flowchart TB
    Main["main.py"] --> Router["app/routes/router.py"]
    Router --> Views["app/views/*"]
    Views --> Controllers["app/controllers/*"]
    Controllers --> Requests["app/requests/*"]
    Controllers --> Services["app/services/*"]
    Services --> Repos["app/repositories/*"]
    Repos --> MySQL["MySQL NEWRIFY"]
    Services --> MLService["MLService"]
    MLService --> PklDir["models/*.pkl"]
```

### Layer rules

| Layer | Location | Responsibility |
|-------|----------|----------------|
| **Views** | `app/views/` | Flet UI only; call controller methods; no SQL or ML |
| **Controllers** | `app/controllers/` | Validate via Request classes; orchestrate services; return results to views |
| **Requests** | `app/requests/` | Input validation (login, signup, analysis, settings) |
| **Services** | `app/services/` | Business logic; never raw SQL |
| **Repositories** | `app/repositories/` | MySQL CRUD only |
| **Domain models** | `app/models/` | Dataclass entity shapes |
| **ML artifacts** | `models/` (root) | Trained `.pkl` files — not Python source code |

**Dependency injection:** `AppContainer` in `app/bootstrap.py` wires repositories → services → controllers once at startup.

**Shared state:** `AppState` and `ViewContext` in `app/context.py` hold session data and callbacks passed to every view builder.

---

## Folder and File Guide

Use this section during a live demo to explain what each part of the project does.

### Root level

| Location | Purpose | Demo talking point |
|----------|---------|-------------------|
| `main.py` | Application entry point; launches Flet via `app.routes.router.main` | "All runtime logic lives under `app/` — this file only starts the app." |
| `requirements.txt` | Python dependencies | Lists Flet, sklearn, MySQL connector, ReportLab, etc. |
| `fake_news_dataset.csv` | Combined training dataset | Used when retraining ML models from the ML Models page |
| `models/` | Serialized classifiers (`.pkl`) and `model_performances.json` | Pre-trained artifacts loaded by `MLService` — not application source code |
| `.env` | Database credentials (not committed) | Point reviewers to `app/config/settings.py` for how vars are loaded |
| `.gitignore` | Ignores venv, secrets, caches, exports, local DB backups | Keeps repo clean of generated files |

### `app/` package

| Location | Purpose | Demo talking point |
|----------|---------|-------------------|
| `app/bootstrap.py` | `AppContainer` — wires repos, services, controllers | "This is how every layer connects at startup." |
| `app/context.py` | `AppState`, `ViewContext` | Session state and navigation callbacks shared by all views |
| `app/config/` | Settings (`.env`, paths) and database initialization | Creates MySQL tables and default admin on first run |
| `app/routes/router.py` | Thin router (~113 lines) | Page setup, theme, navigation, background model loading |
| `app/views/` | All Flet screens and reusable UI components | UI layer — no business logic or SQL |
| `app/controllers/` | Nine controllers — one per feature area | Views call these; controllers call services |
| `app/requests/` | Form/input validators | Validates before any service or DB operation |
| `app/services/` | Core business logic | ML, analysis blending, export, auth, news feed |
| `app/repositories/` | MySQL access only | users, analysis history, logs, news feeds, news sources |
| `app/models/` | Domain dataclasses | Entity shapes (User, Analysis, History, etc.) |
| `app/utils/` | Password hashing, validators, source lists, helpers | Shared non-UI utilities |

### Controllers (`app/controllers/`)

| Controller | Feature |
|------------|---------|
| `AuthController` | Login, register, logout, theme preference |
| `AnalysisController` | Analyze news text / URL |
| `HistoryController` | List and save analysis history |
| `ExportController` | PDF and CSV export + audit log |
| `UserController` | Dashboard stats, user list, status toggle |
| `AdminController` | Admin-specific user management (extends UserController) |
| `SettingsController` | Kaggle and News API credentials |
| `ModelsController` | Train models, load performances |
| `NewsFeedController` | Fetch headlines, auto-analyze pending |

### Views (`app/views/`)

| File / folder | Screen |
|---------------|--------|
| `auth/auth_view.py` | Login and signup |
| `user/dashboard_view.py` | System stats, credibility charts, quick actions |
| `user/analysis_view.py` | Paste text or URL, select ML model, view verdict |
| `user/history_view.py` | Past analysis results |
| `user/export_view.py` | Export history to PDF or CSV |
| `user/news_feed_view.py` | Refresh feed, auto-analyze headlines |
| `admin/users_view.py` | List users, toggle active/inactive |
| `admin/models_view.py` | Train models, view accuracy cards |
| `admin/settings_view.py` | Kaggle and News API keys |
| `shared/` | Buttons, cards, inputs, layout, theme tokens |
| `app_shell.py` | Sidebar, header, view routing |

### MySQL tables (created by `app/config/database.py`)

| Table | Stores |
|-------|--------|
| `users` | Accounts, roles, theme preference, active status |
| `analysis_history` | Text, score, verdict, URL, source credibility, timestamp |
| `news_feeds` | Fetched headlines and analysis status |
| `news_sources` | Domain credibility scores |
| `system_logs` | Login, export, settings, and training audit trail |

---

## Demonstration Guide

Suggested **15–20 minute** presentation flow for defense, capstone, or panel review.

### Before you start

1. Ensure MySQL is running and `.env` is configured.
2. Run `python main.py` and wait for the login screen.
3. Have the sample headlines below ready to paste.

### Sample headlines for consistent results

**Likely fake (sensational):**

> SHOCKING: Doctors HATE this one trick — miracle cure discovered in your kitchen that Big Pharma doesn't want you to know!

**Likely real (factual tone):**

> The central bank announced a quarter-point interest rate adjustment following its monthly policy meeting, citing inflation data released last week.

**Short text (insufficient for analysis):**

> Breaking news today.

Paste the short text to demonstrate the "Insufficient Text" verdict and minimum length handling.

---

### Step-by-step demo script

| Step | Action | What to explain |
|------|--------|-----------------|
| **1. Startup** | Run `python main.py` | Entry point is `main.py`; router loads `AppContainer`, connects MySQL, starts ML model loading in background |
| **2. Login** | Sign in as `admin` / `admin123` | Auth goes through `AuthController` → `AuthService`; passwords are hashed (SHA-256) |
| **3. Signup (optional)** | Register a test user | Show validation errors for weak password or duplicate email via `SignupRequest` |
| **4. Dashboard** | Open Dashboard (default) | Stats from `UserController.get_dashboard_data()` — active users, total analyses, credibility distribution |
| **5. Analyze News** | Paste fake headline → Analyze | Flow: `analysis_view` → `AnalysisController` → `AnalysisService` → `MLService.predict()` |
| **6. Analyze with URL** | Add a credible news URL (optional) | Source score blended 80% text + 20% source when domain is known |
| **7. Real headline** | Paste factual headline → Analyze | Contrast verdict and score with fake example |
| **8. History** | Open History → Refresh | Results saved via `AnalysisRepository`; list from `HistoryController` |
| **9. News Feed** | Refresh Feed → Auto-Analyze | Fetches headlines (API or sample data); pending articles analyzed and scored |
| **10. Export** | Export PDF or CSV | Files saved to `~/Documents/NEWRIFY/exports`; action logged in `system_logs` |
| **11. ML Models** | Open ML Models page | Show accuracy cards from `models/model_performances.json`; explain five algorithms |
| **12. Admin Panel** | List users → Toggle Status | Admin-only; `UserController.toggle_status()` |
| **13. Settings** | Show Kaggle / News API fields | Optional keys; app works without them using local dataset and sample news |
| **14. Theme** | Toggle dark / light mode | Preference saved to `users.theme_preference` via `AuthController.update_theme()` |
| **15. Architecture wrap-up** | Open `app/bootstrap.py`, then `analysis_view.py` → `AnalysisController` → `AnalysisService` | Walk through one full request path across MVC layers |

### Sidebar navigation (all users)

Dashboard → Analyze News → News Feed → History → ML Models → Export Data

### Admin-only sidebar items

Admin Panel → System Settings (visible when logged in as `admin`)

### Code walk-through suggestion (2 minutes)

1. **`main.py`** — one import, one `ft.run(main)` call
2. **`app/routes/router.py`** — creates `ViewContext`, handles navigation
3. **`app/bootstrap.py`** — show `AppContainer` wiring
4. **`app/views/user/analysis_view.py`** — UI calls `ctx.controllers.analysis.analyze(...)`
5. **`app/services/analysis_service.py`** — ML predict + source blend + save to repository

---

## Technical Questions and Answers

Use this section to prepare for oral defense, panel Q&A, or technical interviews about NEWRIFY.

### Architecture and MVC

**Q: Why did you use an MVC-style architecture?**

A: NEWRIFY separates concerns into views (Flet UI), controllers (orchestration), services (business logic), and repositories (MySQL). This makes the codebase easier to maintain, test, and extend — for example, swapping the UI or database layer without rewriting analysis logic.

**Q: What does `AppContainer` do?**

A: `AppContainer` in `app/bootstrap.py` is the dependency-injection root. It instantiates repositories once, injects them into services, injects services into controllers, and exposes a single `Controllers` namespace that all views use.

**Q: What is the difference between `app/models/` and the root `models/` folder?**

A: Root `models/` holds trained machine learning artifacts (`.pkl` files and `model_performances.json`). `app/models/` holds Python dataclasses that describe domain entities such as users and analysis records. They serve completely different purposes and must not be confused.

**Q: What is `ViewContext`?**

A: `ViewContext` in `app/context.py` bundles the Flet page, controllers, session state (`AppState`), theme helpers, and callbacks like `navigate_to` and `show_snackbar`. Every view builder receives one `ctx` object instead of many separate parameters.

**Q: Where does navigation happen?**

A: `ViewContext.navigate_to()` updates `AppState.current_view` and rebuilds the main shell via `app/views/app_shell.py`. The router stays thin; views never import each other directly for routing.

---

### Machine learning

**Q: Which machine learning algorithms does NEWRIFY use?**

A: Five classifiers defined in `app/services/ml_service.py`: Logistic Regression, Random Forest, Gradient Boosting, Support Vector Machine (SVM), and Naive Bayes. Each is wrapped in a scikit-learn Pipeline with a TF-IDF vectorizer.

**Q: How is text converted into features?**

A: TF-IDF vectorization with a maximum of 5000 features, English stop words removed, and lowercase normalization. This is applied inside each model pipeline during training and prediction.

**Q: How is the "best model" selected for Auto mode?**

A: After training, the model with the highest test-set accuracy is chosen as `best_model`. Metrics including cross-validation mean and standard deviation are saved to `models/model_performances.json` and restored on app restart.

**Q: What does the confidence / credibility score represent?**

A: The ML layer returns a `real_score` (0–100) from the classifier's predicted probability for the "real" class. When a known source URL is provided, the final score blends 80% text score and 20% source score. Low model confidence triggers an "Uncertain" verdict.

**Q: What dataset is used for training?**

A: Primarily `fake_news_dataset.csv` at the project root. `KaggleDatasetService` can also download Kaggle fake-news datasets when API credentials are configured. Retraining is triggered from the ML Models page or automatically if no `.pkl` files exist at startup.

**Q: Can the user pick a specific model?**

A: Yes. The Analyze News page dropdown supports Auto (best model) or any of the five named classifiers. The selection is passed through `AnalysisRequest` to `AnalysisController.analyze()`.

---

### Analysis pipeline

**Q: Can NEWRIFY analyze a URL without pasted text?**

A: Yes. `AnalysisService.extract_article_text_from_url()` fetches the page HTML and extracts article text using BeautifulSoup (or a regex fallback). If extraction fails or text is too short, the user is prompted to paste the full article.

**Q: How does source credibility scoring work?**

A: `SourceCredibilityService` extracts the domain from the URL and checks it against built-in credible and unreliable source lists in `app/utils/constants.py`. Unknown domains may be looked up in the `news_sources` MySQL table. Unknown sources receive a neutral score of 50 with a recommendation to verify manually.

**Q: What happens when the submitted text is too short?**

A: If the text is under 80 characters, the service returns an "Insufficient Text" verdict with a neutral 50% score instead of running ML inference, because short snippets are not reliable for classification.

**Q: How are analysis results persisted?**

A: After each analysis, `AnalysisService` saves the result through `AnalysisRepository` into the `analysis_history` table, linked to the current user's ID.

---

### Database

**Q: Why MySQL instead of SQLite?**

A: MySQL provides a production-ready relational database suitable for multi-user deployments, concurrent access, and integration with tools like Laragon. Connection settings are loaded from `.env` via `app/config/settings.py`.

**Q: What tables does the application use?**

A: Five tables: `users`, `analysis_history`, `news_feeds`, `news_sources`, and `system_logs`. They are created automatically by `init_database()` in `app/config/database.py` if they do not exist.

**Q: How are passwords stored?**

A: Passwords are hashed with SHA-256 via `hash_password()` in `app/utils/security.py` before being stored in `users.password_hash`. Plain-text passwords are never saved.

---

### Security and authentication

**Q: How does role-based access control work?**

A: Users have a `role` field (`user` or `admin`). Admin-only sidebar items (Admin Panel, System Settings) are added in `app/views/app_shell.py` only when `user_role == "admin"`. Non-admin users who navigate to admin views are redirected to the dashboard.

**Q: Where is input validation performed?**

A: Request classes in `app/requests/` (e.g. `LoginRequest`, `SignupRequest`, `AnalysisRequest`) validate input before controllers call services. Controllers return structured errors that views display as snackbar messages.

**Q: Are user actions audited?**

A: Yes. Significant actions (login, logout, export, settings changes, model training) are logged to `system_logs` via `LogService` and `AuthService.log_action()`.

---

### APIs, news feed, and export

**Q: Does the news feed work without a News API key?**

A: Yes. If no News API client is configured, `NewsFeedService` falls back to built-in sample headlines so the feature remains demonstrable offline.

**Q: What export formats are supported?**

A: PDF (generated with ReportLab, including summary statistics and history tables) and CSV (raw tabular data). Both are implemented in `app/services/export_service.py` and triggered via `ExportController`.

**Q: Where are exported files saved?**

A: By default to `~/Documents/NEWRIFY/exports/` with a timestamped filename. The export directory is also defined in `app/config/settings.py` as `EXPORTS_DIR`.

---

### Flet and UI

**Q: Why Flet for the user interface?**

A: Flet allows building a cross-platform desktop UI entirely in Python without a separate HTML/JavaScript frontend. This keeps the stack unified and aligns with the MVC separation — views are pure Flet control trees.

**Q: How does dark mode work?**

A: The app maintains light and dark theme palettes in `app/views/shared/theme_palette.py`. Toggling updates `AppState.theme`, switches Flet's `ThemeMode`, and persists the preference to MySQL for logged-in users.

**Q: What shared UI components exist?**

A: `app/views/shared/` provides reusable buttons, cards, input fields, layout shell, and theme tokens. `app/views/helpers.py` wraps them with the current theme from `ViewContext`.

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---------|--------------|-----|
| `Database connection failed` | MySQL not running or wrong `.env` values | Start MySQL (Laragon), verify `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` |
| `Models not trained` warning | No `.pkl` files in `models/` | Wait for background init, or train from ML Models page |
| News feed shows sample data only | News API key not configured | Add key in System Settings (admin), or use sample data for demo |
| Export folder won't open | OS path permissions | Check `~/Documents/NEWRIFY/exports/` manually |
| `newsapi-python not installed` | Optional dependency missing | Run `pip install newsapi-python` or demo without live news |
| Login fails for admin | Database not initialized | Restart app; check console for `[DB] Default admin account ready: True` |

---

## Project Tree

```
NEWRIFY/
├── main.py                      # Entry point
├── requirements.txt             # Python dependencies
├── fake_news_dataset.csv        # ML training data
├── README.md                    # This file
├── .env                         # DB credentials (create locally)
├── models/                      # Trained .pkl files + performances JSON
│   ├── logistic_regression.pkl
│   ├── random_forest.pkl
│   ├── gradient_boosting.pkl
│   ├── svm.pkl
│   ├── naive_bayes.pkl
│   └── model_performances.json
└── app/
    ├── bootstrap.py             # AppContainer (DI wiring)
    ├── context.py               # AppState, ViewContext
    ├── config/                  # settings.py, database.py
    ├── routes/                  # router.py (thin Flet main)
    ├── views/                   # Flet UI (auth, user, admin, shared)
    ├── controllers/             # Feature orchestration (9 controllers)
    ├── requests/                # Input validation
    ├── services/                # Business logic + ML
    ├── repositories/            # MySQL CRUD
    ├── models/                  # Domain dataclasses
    └── utils/                   # Security, validators, constants
```

---

## License

Add your project license and author information here.
