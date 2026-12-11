
# Progress Tracker (for continuing in a new AI chat)

## Project
Incubyte TDD Kata: Event Ticket Booking System. Deadline: 13 Dec, 10 PM.

## Tech choices
- Backend: FastAPI (Python 3.13), SQLAlchemy, PostgreSQL (Neon), JWT (PyJWT), bcrypt
- Backend tests: pytest, httpx, pytest-cov
- Frontend: React + Vite + Tailwind, React Router, axios
- Frontend tests: Vitest + React Testing Library
- CI: GitHub Actions. Deploy: Render (backend), Vercel (frontend)

## Folder structure (backend/app)
core = settings/security, db = connection, models = tables,
schemas = request/response shapes, repositories = DB access,
services = business rules, routers = API endpoints

## Rules I follow
- TDD: commit failing test (test:), then passing code (feat:), then cleanup (refactor:)
- Add "Co-authored-by" line to every commit where AI helped
- Save every AI chat in prompts/

## Done
- [x] Project setup
- [x] Health check endpoint (first TDD cycle)
- [x] User registration with password hashing
- [x] User login with JWT access token

## Next
- [ ] Events CRUD + admin check + unique event code
- [ ] Search events
- [ ] Booking + all rules (incl. last-seat race condition)
- [ ] My bookings + cancel
- [ ] Frontend
- [ ] CI, deploy, README, screenshots, test report, prompts export
