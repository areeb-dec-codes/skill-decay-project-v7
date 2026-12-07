# Presentation and viva guide
1. Problem: students forget topics when they do not revise regularly.
2. Solution: a personal dashboard with model-based retention and revision scheduling.
3. Architecture: browser → Python JSON API → SQLite. Explain separation of concerns.
4. Start server, open localhost, click demo. Show live metrics and overdue skills.
5. Add a Programming skill with baseline 90 and a date 15 days ago. Explain exponential decay.
6. Record practice. Show updated retention and next revision date.
7. Take quiz (Queue, Sorted data, while). Show score and analytics history.
8. Edit threshold in Settings; inspect Reminders. Sign out and register a separate account to demonstrate isolation.
9. Show ER diagram and automated test output.
10. Explain limitations: estimates, category quizzes, in-app reminders only.

Viva: Why SQLite? Embedded relational database, easy local setup. Why hash passwords? Avoid storing plaintext. Why exponential decay? Simple configurable monotonic model. Why foreign keys? Referential integrity. Why sessions? Identify authenticated users across requests. Why server-side grading? Avoid trusting a client-supplied score. What is the difference between FR and NFR? Features versus quality/constraints.

V2: open DSA, choose Arrays and Hard, complete a randomized quiz, inspect answer feedback, then repeat. Add a custom topic as a skill with DSA as its category. Show the dashboard donut and reminders. Explain offline bank limitations.
