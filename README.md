# BlindTally

Secure campus voting. Students register, an admin approves them, each approved student casts one anonymous encrypted vote per election, and results stay hidden until the election closes.

Data Communication and Computer Networks Lab, Project 01, Phases 1 and 2: backend, database, sockets, Vue frontend and a two VM deployment.

## Stack

| Part | Choice |
| --- | --- |
| API | FastAPI, Python 3.12, uvicorn, port 8000 |
| Database | PostgreSQL 16, SQLAlchemy ORM, psycopg2-binary |
| Auth | PyJWT (HS256) in an HttpOnly cookie, bcrypt |
| Encryption | cryptography (Fernet), HMAC-SHA256 blind index |
| Frontend | Vue 3, Vite, vue-router, plain `fetch` |
| Web server | Nginx on VM1, serves the build and proxies `/api/` |
| App server | gunicorn with uvicorn workers on VM2, run by systemd |
| Sockets | Python `socket`, port 9000 (`sockets/`) |
| Tests | pytest |

## Setup (Windows, from the repo root)

1. Install PostgreSQL 16 and follow `docs/postgres_setup.md`
2. Create the environment

```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m scripts.gen_secrets
```

3. Create `backend\.env` (never committed) from `.env.example`, paste the four generated values, then fill the rest

| Variable | Meaning |
| --- | --- |
| ENV | `dev` or `prod` (`/docs` only exists in `dev`) |
| DATABASE_URL | `postgresql+psycopg2://blindtally_app:PASSWORD@127.0.0.1:5432/blindtally` |
| JWT_SECRET, INDEX_KEY | random strings, 32+ chars |
| FERNET_KEY | encrypts student ids |
| BALLOT_KEY | encrypts votes |
| SERVER_IP | this laptop's LAN IP (`ipconfig`) |
| COOKIE_SECURE | `false` while the site is served over plain HTTP, must be `true` when ENV=prod |
| CORS_ORIGINS | comma separated full origins, no wildcard. `http://localhost:5173` on the laptop, `http://192.168.13.10` on the VMs |
| TRUSTED_PROXY_IP | leave empty on the laptop, VM1's address (192.168.13.10) on VM2 |
| ADMIN_EMAIL, ADMIN_PASSWORD | only for the seed step |

The four keys must all be different. Each laptop has its own `.env`. Losing or changing FERNET_KEY or BALLOT_KEY makes existing encrypted data unreadable.

4. Create tables, seed the admin, then delete `ADMIN_PASSWORD` from `.env`

```
python -m scripts.init_db
python -m scripts.seed_admin
```

5. Run

```
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

6. Test (see `docs/testing.md` for the test database)

```
pip install -r requirements-dev.txt
python -m pytest -q
```

Sockets and their four tests: `docs/socket_tests.md`.

## Frontend

Node 20.19 or newer. Start the backend first, then in a second terminal:

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The dev server sends `/api` requests to `127.0.0.1:8000`, so the browser only talks to one origin and the cookie works.

`npm run build` writes `frontend/dist`, which is what gets copied to VM1.

Pages: home, register, sign in, change password, elections (list and ballot with results), admin (approvals, new election, candidates, close) and a status page that shows `/health` and `/whoami`.

## Deployment

Two Ubuntu Server VMs on a host-only network, 192.168.13.0/24, static IPs with netplan and no gateway on that adapter.

| VM | Address | Runs |
| --- | --- | --- |
| bsai25013-web | 192.168.13.10 | Nginx, the frontend build |
| bsai25013-api | 192.168.13.20 | gunicorn (`blindtally.service`), PostgreSQL on 127.0.0.1 |

The browser only talks to VM1. Nginx serves the build, falls back to `index.html` for Vue routes, and proxies `/api/` to `http://api.lab.local:8000` with `X-Real-IP` and `X-Forwarded-For`. `api.lab.local` is mapped to VM2 in `/etc/hosts` on VM1.

Step by step commands are in `deploy/README.md`, the configs are in `deploy/`.

## API

Prefix `/api/v1`. Every response is `{"success": bool, "data": ..., "error": str or null}`. Invalid input is 400 (never 422), unexpected failures are a generic 500.

| Method | Path | Who | Result |
| --- | --- | --- | --- |
| GET | /health | anyone | hostname, ip, database true/false |
| GET | /whoami | anyone | client ip (socket peer), x_real_ip, server ip, local or remote |
| POST | /auth/register | anyone | 201, account waits for approval |
| POST | /auth/login | anyone | 200 + cookie, generic 401 on any failure |
| POST | /auth/logout | anyone | 200, kills all tokens of the user |
| GET | /auth/me | logged in | id, email, role, is_approved, decrypted student_id |
| POST | /auth/change-password | logged in | 200 + fresh cookie, old tokens die |
| GET | /elections | logged in | elections with state and has_voted |
| GET | /elections/{id} | logged in | election with candidates |
| POST | /elections/{id}/vote | approved user | 201, one vote per election |
| GET | /elections/{id}/results | logged in | 403 until closed, then tally |
| GET | /admin/users | admin | users with decrypted student ids |
| PATCH | /admin/users/{id}/approve | admin | approves a user |
| POST | /admin/elections | admin | 201 |
| POST | /admin/elections/{id}/candidates | admin | 201, only before any ballot exists |
| POST | /admin/elections/{id}/close | admin | closes an open election |

Roles are `user` and `admin`. The admin is created by `seed_admin`, cannot be registered through the API and cannot vote.

## Security design

| Area | What is done |
| --- | --- |
| Passwords | bcrypt cost 12, 10 to 72 bytes (bcrypt ignores the rest), dummy hash on unknown emails so timing does not reveal accounts |
| Login | one generic 401, 5 failures lock the account for 5 minutes (atomic SQL update), per IP rate limit |
| JWT | HS256 pinned on decode, `exp` `iat` `sub` `ver` required, 20 minutes, cookie only |
| Cookie | HttpOnly, SameSite=Strict, Secure from COOKIE_SECURE, path `/api/v1` |
| Revocation | `users.token_version` is checked on every request, bumped on logout and password change |
| Roles | loaded from the database on every request, never trusted from the token |
| CSRF | SameSite=Strict plus an Origin check on POST PUT PATCH DELETE, JSON content type only |
| Request limits | body max 10,000 bytes, chunked bodies refused, unknown fields refused, path ids bounded |
| Headers | nosniff, X-Frame-Options DENY, no-referrer, no-store on the API |
| CORS | explicit origins only, credentials allowed |
| Secrets | startup refuses weak, placeholder, duplicate or malformed keys, `.env` is gitignored |
| Errors | fixed messages, input is never echoed, 500 is generic |
| Database | ORM only, app role is not a superuser, PostgreSQL listens on localhost only |
| Docs | `/docs` `/redoc` `/openapi.json` exist only when ENV=dev |

## Voting and anonymity

| Table | Holds |
| --- | --- |
| participation | election id + user id, unique pair, no timestamp. Says who voted, not what |
| ballots | random UUID, election id, encrypted choice. No user column, no timestamp |

- Student ids are Fernet encrypted, a separate HMAC blind index gives the uniqueness check
- Ballots use their own key and are sealed with the election's open time, so the token does not leak when the vote was cast
- The vote is one transaction: lock the election row, check it is open by the server clock, check the candidate belongs to it, insert participation and ballot. A duplicate hits the unique constraint and returns 409, so 8 parallel requests give exactly one vote
- Closing and adding candidates take the same row lock, so a vote can never slip in around a close
- Results are read in random order and the vote response carries no ballot id

## Known limitations

- Participation and ballot rows are written in one transaction and share the same Postgres xmin, so anyone with database read access can link a voter to their ballot. Fixing this needs the ballot written separately from participation
- The rate limiter is in memory, per worker and per IP. Behind Nginx it uses `X-Real-IP`, and only when the connection comes from `TRUSTED_PROXY_IP`, otherwise every client would look like the proxy
- The site runs over plain HTTP, so traffic and the cookie are not encrypted in transit
- Registering with a taken email or student id returns 409, which reveals that it exists
- Logout ends every session of that user
- No email verification, the admin approval is the trust step
- A JWT is signed, not encrypted: anyone holding it can read its claims
- Role checks are FastAPI dependencies on routes (`require_admin`, `require_member`) instead of ASGI middleware, so each protected route states its rule and none can be skipped by path matching
- `/whoami` reports the socket peer as `client_ip`, so behind Nginx that is VM1, the real client is in `x_real_ip`

## Layout

```
backend/app        api code
backend/scripts    init_db, seed_admin, gen_secrets
backend/tests      pytest suite
frontend           Vue 3 app (src, vite config)
deploy             nginx, systemd, netplan, hosts and pg_hba lines, VM steps
sockets            server.py, client.py
docs               setup, socket tests, testing, Phase 2 evidence
```
