# SkillDecay
Local student skill retention workspace. Python 3.10+ only; no pip or npm installation needed.

1. Extract ZIP. Open SkillDecay folder in VS Code.
2. Open terminal and run `python app.py` (Windows alternative: `py app.py`).
3. Open http://localhost:8000 in Chrome or Edge. Keep terminal running.
4. Click Try demo workspace, or create your own account.
5. Stop with Ctrl+C. SQLite data persists in skilldecay.db. If port 8000 is busy, change the port in app.py and browser URL.

Demo credentials: demo@skill.local / Demo12345! (local demonstration only). Demo dates are seeded relative to first database creation. To reset, stop server, back up then remove skilldecay.db and restart. Database is automatically created.

Files: app.py (HTTP API, model, SQLite schema), index.html (shell), app.js (frontend), style.css (responsive theme), test_app.py (automated tests), docs/ (SRS, diagrams, testing and demo guide). Run `python -m unittest -v` to test using an isolated temporary database.

Local-only prototype: no external email/push reminders, no scientific validation, no production deployment security hardening. Quiz questions are category-based, not generated for arbitrary skills. Profile supports display name and model settings, not password reset. Browser visual testing is not automated.

## Version 2
Six demo subjects: DSA, ITM, MVC, SE, PST and Fehm-ul-Quran. Add a skill with a subject category or type a custom category. Assessments sample up to five questions and shuffle options server-side. Topic and difficulty filters may return fewer questions; hard questions currently exist only for DSA arrays and MVC partial derivatives. Custom subjects can track retention but have no quiz bank. Questions are offline and not AI-generated. Start with `python app.py` as before.

## V3
Open Intelligence from the sidebar for forecasts, what-if analysis, time-budget planning, dependency review and confidence history. Add individual topics by their exact names (e.g. BST, AVL, Linked Lists) for dependency review. Adaptive quizzes use existing question bank and may fall back to Mixed. Practice now accepts minutes and activity type. The UI uses smoke gray, navy and violet. Browser visual testing has not been performed. Practical assessment is limited to existing objective questions, not a code execution judge.

## V6: AI quizzes and themes
Windows PowerShell: set `$env:GEMINI_API_KEY = 'YOUR_KEY'` in the terminal before `python app.py`. Use your own eligible API account; never share the key or commit it. Optional `$env:GEMINI_MODEL = 'gemini-flash-lite-latest'` overrides the default model. Internet and available quota required. Select AI generated in quiz configuration. Skill name, category, topic and difficulty are sent to Gemini; no account details are intentionally sent. Generated answers may be inaccurate. Offline fallback is available only when matching bank questions exist. Theme toggle persists locally. No new dependencies.
