# Test plan and cases
Automated evidence: test-results.txt. Integration checks run against a temporary SQLite database.
| Case | Expected | Verification |
|---|---|---|
| Unauthenticated state | 401 | Automated |
| Invalid login | 401 | Automated |
| Demo login | Four skills | Automated |
| Register | Empty private workspace | Automated |
| Cross-account delete | 404 | Automated |
| Add/edit skill | Updated persisted name | Automated |
| Practice | 80 becomes 95 on same day | Automated |
| Quiz | Correct answers score 100 | Automated |
| Incomplete quiz | 400 | Automated |
| Settings | Updated display name | Automated |
| Delete skill | Related events removed | Automated |
| Logout | Session rejected | Automated |
| Decay | Time reduces score; practice frequency slows decay | Automated |
| Mobile layout | Sidebar wraps, cards fit | Manual pending |
| Dialog and chart interaction | Forms submit; chart tooltip visible | Manual pending |
| Reminder UI | Due skills appear | Manual pending |
| Restart | Data remains | Manual pending |

V2 automated workflow verifies six seeded subjects, randomized option grading and rejection of reused attempt tokens. Browser layout and all subject/difficulty combinations require manual testing.
