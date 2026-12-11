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
- [x] Events CRUD + admin check + unique event code
- [x] Search events
- [x] Ticket booking with atomic seat reservation and last-seat race protection
- [x] My bookings (logged-in user's bookings)
- [x] Cancel bookings and return seats safely
- [x] Prevent deleting events with confirmed bookings
- [x] Delete events when all bookings are cancelled
- [x] Admin creation/promotion script
- [x] Backend tests: 63 passed, 1 warning

## Next
- [ ] Frontend
- [ ] CI and deployment
- [ ] README, screenshots, test report, prompts export