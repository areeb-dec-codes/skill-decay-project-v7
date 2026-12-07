# SkillDecay — Software Requirements Specification
Version 1.0 | University Software Engineering Project

## 1. Introduction
SkillDecay is a local web application for students to organize learned skills and plan revision using estimated retention.
## 2. Problem statement
Students often lose track of when they last practiced a topic. A lack of structured feedback makes revision planning difficult.
## 3. Objectives
Centralize skills, estimate retention, encourage revision, assess knowledge and provide a history of learning activity.
## 4. Scope
Individual student accounts, four skill categories, manual practice logs, category quizzes, configurable decay, in-app reminders and analytics. External notifications, instructor accounts and scientific measurement are excluded.
## 5. Functional requirements
| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR1 | Register, sign in and sign out | Valid credentials create a session; invalid credentials rejected |
| FR2 | Manage skills | Add, edit and delete owned skills with category and dates |
| FR3 | Estimate retention | Current percentage recalculated from baseline, elapsed days, practice and quiz |
| FR4 | Schedule revision | User sets due date; practice resets due date to seven days later |
| FR5 | Reminders | Display skills due today or below threshold |
| FR6 | Assessment | Three category questions, server-side grading |
| FR7 | History | Practice and quiz events persist with dates and scores |
| FR8 | Dashboard and analytics | Aggregate current retention and display activity and category charts |
| FR9 | Profile | Edit display name, decay rate and reminder threshold |
## 6. Non-functional requirements
NFR1: Salted PBKDF2-SHA256 password hashes; HttpOnly SameSite session cookies; ownership checks. NFR2: Responsive layout for desktop and mobile. NFR3: Local operation without internet or external dependencies. NFR4: SQLite persistence and foreign keys. NFR5: Validation and visible errors. NFR6: Maintainable separation of presentation and server logic. NFR7: Performance target under two seconds for ordinary local requests (not benchmarked). NFR8: Explicit model-estimate disclaimer.
## 7. Use case diagram
See diagrams.html, diagram 1.
## 8. Use case descriptions
| Use case | Preconditions | Main flow | Alternative/postcondition |
|---|---|---|---|
| Register/login | None | Enter credentials; server validates; creates session | Invalid or duplicate credentials rejected |
| Manage skill | Signed in | Enter name/category/baseline/dates; save | Invalid input rejected; deletion removes history |
| Practice | Own skill | Select Practice; server estimates current retention, boosts baseline and logs event | Missing/foreign skill rejected |
| Quiz | Own skill | Load category questions, answer all, submit | Incomplete answers rejected; score stored |
| Reminders | Signed in | View due list | Empty list if nothing due |
| Analytics | Signed in | Load skills and events; aggregate and chart | Empty state for new user |
| Settings | Signed in | Change name/rate/threshold | Invalid range rejected |
## 9. SRS interfaces and constraints
Browser communicates via JSON over localhost HTTP. Python 3.10+ and SQLite required. Categories: Programming, Mathematics, Design, Communication. Single local server; no external service. User data isolated by session identity.
## 10. Architecture
Three logical tiers: browser presentation, Python HTTP/application layer, SQLite persistence. See diagram 2.
## 11. Data flow
Student supplies credentials, skills, quiz answers and practice actions. Authentication resolves session; skill service calculates retention and stores events; dashboard reads owned records. See diagrams 3 and 4.
## 12–13. ER and database design
See diagram 5. Users(id PK, name, email UNIQUE, password hash, rate, threshold); sessions(token PK, user_id FK, expires); skills(id PK, user_id FK, name, category, baseline, last, frequency, quiz, due); events(id PK, skill_id FK, day, kind, score). User-to-skill and user-to-session are one-to-many; skill-to-event is one-to-many. Deleting skill cascades events. Quiz bank is application code, not a database table.
## 14–15. Activity and sequence diagrams
See diagrams 6 and 7 for practice and quiz flows.
## 16. Testing plan
Run isolated HTTP integration tests and model unit tests with unittest. Manually verify desktop/mobile layout, dialog controls, charts and empty states. See TESTING.md and test-results.txt.
## 17. Test cases
See TESTING.md for expected results and verification status.
## 18. Implementation
Retention = baseline × exp(-rate × days / (1 + 0.12 × practice count + 0.5 × last quiz score / 100)). Days are nonnegative. Default rate .05. Practice sets baseline to min(100, current + 15), increments frequency and resets last activity. Quiz sets baseline to 0.4 × current + 0.6 × score; last quiz score updates effective rate. Both schedule revision seven days later. Due condition: date reached OR retention below threshold. Charts display actual recorded event scores (practice estimates and quiz scores), not continuous historical retention. All calculations are heuristic.
## 19. Limitations
No scientific calibration, fixed category question bank, no external reminders, no password reset, no deployment TLS/rate limiting, no independent accessibility or load audit. Practice is self-reported; repeated practice clicks increase estimates. Editing baseline is manual. Deleting skills removes history.
## 20. Future enhancements
Skill-specific quiz bank, spaced repetition calibration, notification service, password recovery, accessibility testing, deployment security, export and historical snapshots.
## 21. Conclusion
SkillDecay demonstrates requirements, architecture, relational persistence, authentication, configurable business logic and a responsive interface in a local academic prototype.

## Version 2 amendment (supersedes fixed quiz descriptions)
FR: select subject, topic and difficulty; server samples up to five questions without replacement and shuffles options; issue an opaque attempt token; validate token ownership and grade once; display correct answers and topic feedback. Custom categories are permitted for tracking. Six university subjects are seeded. Topics filter assessments, while retention is tracked per skill record. To track a topic independently, add it as a skill under its subject. The question bank is local Python data, not an AI service or official syllabus. Hard difficulty is limited to DSA arrays and MVC partial derivatives. Dashboard adds activity distribution and due reminders.
Database addition: attempts(token PK, user_id FK users.id, skill_id FK skills.id ON DELETE CASCADE, payload JSON). Payload stores randomized questions and answer keys; only questions/options are returned before submission. Successful submission deletes attempt and updates skill and event. Abandoned attempts remain stored.

## V3 extension (implemented)
The Intelligence screen computes exponential forecasts from current retention and effective decay rate, compares no revision with a hypothetical 15-point boost every third day, estimates threshold crossing, and allocates a user-entered time budget to lowest-retention skills first. The dependency review uses a fixed list of prerequisite names and flags low-retention prerequisites; it does not infer actual knowledge of dependent topics. Adaptive quizzes choose difficulty from the last score and fall back to mixed when unavailable. Confidence is recorded alongside quiz scores. Practice logs store minutes and activity type. Events now include minutes (integer), activity (text), confidence (nullable real). Existing diagrams describe the base architecture; the V3 supplement describes these extensions. Forecasts are client-side and hypothetical, not validated predictions.

## V6 extension
Authenticated assessment requests may invoke Gemini server-side using an environment key. The response must contain five distinct questions with three distinct options and valid answer indices; existing server-side attempt storage and scoring are reused. Matching offline questions are used if generation fails. Theme preferences persist in browser local storage; reduced-motion preferences disable animations. External service availability and generated question correctness are limitations.
