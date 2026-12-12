# EventHub · Event Ticket Booking System

![CI](https://github.com/Neelaaaaa/event-ticket-booking/actions/workflows/ci.yml/badge.svg)

EventHub is a full-stack ticket booking app I built for the Incubyte TDD kata. You can browse and search upcoming events, book tickets, and cancel a booking before the event starts. Admins can add, edit and delete events and add more seats.

| | |
|---|---|
| **Live app** | https://event-ticket-booking-amber.vercel.app |
| **API docs (Swagger)** | https://event-ticket-booking-api-zv4d.onrender.com/docs |
| **Demo user login** | `demo@eventhub.com` / `9480672980` (or register your own account) |
| **Admin login** | Shared privately in my submission message |

> The API is on Render's free plan, so it goes to sleep when nobody is using it. If the first request takes up to a minute, that's why. After it wakes up, everything is fast.

---

## What I paid extra attention to

- **Seats can't be oversold.** Booking uses one SQL statement that only reduces the seats if enough are left (`UPDATE ... SET seats = seats - n WHERE seats >= n`). The check and the change happen together in the database, so two people can't both grab the last seat. Cancelling works the same way: a booking can only go from confirmed to cancelled once, so the seats can't be given back twice.
- **Old bookings keep their price.** Each booking saves the total price at the moment it was made, so changing an event's price later doesn't change what people already paid.
- **Rules the brief didn't mention.** Event codes ignore capitals (`evt-1` and `EVT-1` count as the same code). An event with confirmed bookings can't be deleted. All times are stored in UTC.
- **A layered backend.** Routers only deal with HTTP, services hold the business rules, and repositories are the only code that touches the database. Services raise their own errors, and one handler turns them into HTTP responses.
- **Admin set up from settings.** If `ADMIN_EMAIL` and `ADMIN_PASSWORD` are set, the app creates or promotes that admin when it starts. It never changes an existing user's password, and running it again is harmless.
- **CI/CD.** GitHub Actions runs all backend and frontend tests on every push, and Render and Vercel redeploy from `main`.
- **A ticket-style design.** Event cards look like tear-off tickets. I checked the layout at iPhone SE, iPhone 12 Pro and Pixel 7 sizes.

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python 3.13, FastAPI, SQLAlchemy 2.0, Pydantic v2, PyJWT, bcrypt |
| Database | SQLite locally, PostgreSQL (Neon) in production |
| Frontend | React, Vite, Tailwind CSS v4, React Router, axios |
| Testing | pytest, pytest-cov, Vitest, React Testing Library |
| DevOps | GitHub Actions, Render (API), Vercel (frontend), Neon (database) |

## Project structure

```text
backend/
  app/
    core/          settings, security (JWT, hashing), domain errors, time helpers, admin bootstrap
    db/            database connection
    models/        User, Event, Booking tables
    schemas/       request and response shapes
    repositories/  all database access
    services/      business rules (auth, events, bookings)
    routers/       API endpoints and auth dependencies
    scripts/       create_admin command-line script
  tests/           pytest suite
frontend/
  src/
    api/           axios client (adds the token, handles expired logins) and endpoint modules
    context/       logged-in user state
    components/    TicketCard, StubNotches, BookingModal, SearchFilters, EventForm, ...
    pages/         Auth, Events, My Bookings, Admin
    utils/         error, token, status and format helpers
docs/              screenshots and test reports
prompts/           my AI chat history (share links)
.github/
  workflows/
    ci.yml         GitHub Actions: runs backend and frontend tests
```

## API

| Method | Endpoint | Who can use it |
|---|---|---|
| POST | `/api/auth/register` | Anyone |
| POST | `/api/auth/login` | Anyone |
| GET | `/api/events` | Logged in (upcoming events, soonest first) |
| GET | `/api/events/search?name=&venue=&category=&date_from=&date_to=&min_price=&max_price=` | Logged in |
| POST | `/api/events` | Admin |
| PUT | `/api/events/{id}` | Admin |
| DELETE | `/api/events/{id}` | Admin (blocked if the event has confirmed bookings) |
| POST | `/api/events/{id}/add-seats` | Admin |
| POST | `/api/events/{id}/book` | Logged in |
| GET | `/api/bookings/me` | Logged in |
| POST | `/api/bookings/{id}/cancel` | Only the person who made the booking |

Errors come back as `{"detail": "a clear message"}` with a fitting status code (400, 401, 403, 404, 409 or 422).

## Run it locally

**You need:** Python 3.13+, Node 22+ and Git.

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate            # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python -m app.scripts.create_admin --email admin@eventhub.com --password admin123
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000 (Swagger docs at `/docs`) and uses a local SQLite file by default.

Optional settings (environment variables or `backend/.env`):

| Variable | What it does | Default |
|---|---|---|
| `DATABASE_URL` | Database connection (`postgresql://...` works too) | `sqlite:///./app.db` |
| `JWT_SECRET_KEY` | Secret used to sign tokens. **Change it in production.** | a dev-only value |
| `CORS_ORIGINS` | Frontend addresses allowed to call the API, as a JSON list | `["http://localhost:5173"]` |
| `ADMIN_EMAIL` | Email for the admin account created or promoted at startup | not set |
| `ADMIN_PASSWORD` | Password for the admin account created or promoted at startup | not set |
| `ADMIN_NAME` | Admin display name | `Admin` |

### Frontend

```bash
cd frontend
npm install
copy .env.example .env           # Mac/Linux: cp .env.example .env
npm run dev
```

Open http://localhost:5173 and log in with the admin account above, or register a new user.

## Tests

```bash
cd backend && pytest --cov=app --cov-report=term-missing
cd frontend && npm test
```

### Test report

| Suite | Result | Full output |
|---|---|---|
| Backend (pytest) | **70 passed**, **93% coverage** | [docs/test-report-backend.txt](docs/test-report-backend.txt) |
| Frontend (Vitest) | **27 passed** | [docs/test-report-frontend.txt](docs/test-report-frontend.txt) |

Both suites also run in GitHub Actions on every push.

### How I used TDD

- **Backend:** each of these features has a `test:` commit that fails, followed by a `feat:` commit that makes it pass:
  - health check, registration, and login with JWT
  - admin event creation, event listing and search, and updating, deleting and adding seats to events
  - ticket booking with last-seat protection, my bookings, and booking cancellation
  - blocking deletion of events with confirmed bookings
  - CORS, PostgreSQL connection URL handling, and admin creation or promotion at startup
- **Frontend:** the error-message helper, the JWT token decoding helper, the event status and price/date formatting helpers, and the `TicketCard` component were written test-first. The `BookingModal` tests were written **after** the component (the commit message says so). The login state (token storage), the pages and the admin screens were built first and checked by hand in the running app.
- **Refactoring:** a `refactor:` commit moved the duplicated ticket-notch markup into a reusable `StubNotches` component. I ran the frontend tests and the production build after the change, and CI passed on the push.

## Screenshots

| Login | Events |
|---|---|
| ![Login](docs/screenshots/login.png) | ![Events](docs/screenshots/events.png) |

| Booking popup | My bookings |
|---|---|
| ![Booking](docs/screenshots/booking.png) | ![My bookings](docs/screenshots/my-bookings.png) |

| Admin |
|---|
| ![Admin](docs/screenshots/admin.png) |

| Mobile: events | Mobile: booking popup |
|---|---|
| ![Mobile events](docs/screenshots/mobile-events.png) | ![Mobile booking](docs/screenshots/mobile-booking.png) |

## Known limitations

- **The last-seat protection is tested, but not load-tested.** My test shows that a second reservation for the last seat is refused. I haven't fired truly parallel requests at it.
- **I only verified PostgreSQL on the deployed app.** Windows blocked the PostgreSQL driver on my laptop, so local runs and CI use SQLite. The live app on Render and Neon uses PostgreSQL, and I tested booking, cancelling and the delete rule there by hand.
- **Prices are stored as exact decimals.** SQLite prints a warning about that; PostgreSQL doesn't.
- **Tokens last 60 minutes and there's no refresh.** When one expires, the frontend logs you out.
- **Admins only see upcoming events.** The list endpoint returns upcoming events only, as the brief describes.

## Problems I ran into and how I solved them

| Problem | What happened | What I did | Where to find it |
|---|---|---|---|
| A duplicate file got committed | A copy of the booking schema ended up in the wrong folder (`backend/app/booking.py`) and went into a commit. | I noticed it in the commit output, removed it with `git rm` and ran the tests again. | Claude chat |
| Frontend files were missing | `AuthContext.jsx` and several API and utility files didn't exist, so the pages couldn't load. | I checked with `Test-Path` and a full file listing, worked out exactly what was missing, and rebuilt it in dependency order, with tests first for the helpers. `npm run build` confirmed every import worked. | Claude chat |
| Unexpected changes before pushing CI | `git status` showed backend files modified that I didn't expect. | I looked at `git diff` and `git log` before committing anything, so I never used a blanket `git add .`. | Claude chat |
| Trouble with the Neon connection string | The string I copied was only 42 characters long, and the pooled address caused problems. | I saved it in a private file outside the repo, checked its length and format without printing it, and used the direct (non-pooled) address. | Claude chat |
| Windows blocked the PostgreSQL driver | Windows Application Control stopped the driver on my laptop, so I couldn't test Neon locally. | Local tests and CI use SQLite. I verified PostgreSQL on the deployed app (Render and Neon). | Claude chat |
| Neon's SQL Editor wouldn't connect | The editor failed in Incognito and on a phone hotspot, so I couldn't promote my live admin with SQL. | With Claude's help I added admin creation from environment settings, test-first. It promotes an existing user without touching their password. Then I confirmed admin login and event creation on the live API. | Claude chat |
| Connecting Vercel to Render | The frontend needed the right API address, and the backend had to allow requests from the Vercel address (CORS). | I set `VITE_API_URL`, added the Vercel address to `CORS_ORIGINS`, and tested login, booking and cancelling on the live site. | ChatGPT chat |
| Keeping seat counts correct | Booking and cancelling had to keep seats right, even if someone cancels twice. | I used conditional database updates: seats are taken only if enough are left, and given back only when a confirmed booking is cancelled. | Claude chat |

## My AI Usage

### Tools I used

- **Claude (claude.ai):** my main tool. It helped me plan the project and make architecture decisions, and it wrote most of the tests and code, following the test-first plan we agreed on. It also guided me through deployment.
- **ChatGPT:** step-by-step help with Windows PowerShell commands, making sense of errors, troubleshooting the Neon connection and checking the deployment.
- **Google Gemini:** I used it to look at other solutions and compare approaches.

### How I used them

- **Planning.** I gave Claude the project requirements. We picked the tech stack, designed the layered backend and split the work into small tasks.
- **Comparing answers.** I compared what Claude, ChatGPT and Gemini suggested and chose by testing, not by taking the first answer.
- **Tests first, then code.** AI drafted the backend tests and code. I ran every command myself, checked that each test failed first and passed afterwards, and made a separate commit for each step.
- **Design.** I looked at BookMyShow to see how a real ticketing site shows events and bookings, then compared four style previews and picked the premium ticket look. BookMyShow was only for inspiration. I didn't copy any code from it.
- **Overselling.** I asked how to stop two people booking the last seat. Claude suggested the atomic conditional update, and I asked it to explain why it works before I used it.
- **Debugging and deployment.** The problems table above covers this. I ran each step, read the errors, and tested the deployed app myself.

Commits where Claude helped have a `Co-authored-by` line. ChatGPT and Gemini gave me guidance, commands and alternative approaches, and I didn't commit any code written by them. My full, unedited chat history is in [`prompts/`](prompts/).

### Reflection

Most of the code in this project was written by AI. My part was steering it, running and checking every step, and testing the app locally and live. AI made me a lot faster at writing tests, fixing errors and deploying, but I still had to catch its mistakes, like the duplicate file and the missing frontend files. Along the way I learned how a React frontend talks to an API, how JWT login and the admin check work, why one conditional SQL update stops overselling, and how test-first development changes the way I write code. If I did it again, I'd write the frontend page tests first, run a real parallel-booking test, and deploy earlier, so problems like the Neon connection show up sooner.