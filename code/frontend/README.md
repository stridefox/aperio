# Aperio Frontend

React + Vite single-page app for Aperio, using MUI for components, React Router for pages and axios for API calls.

It covers logging in and out, session handling, a permission-based main menu, the Administration pages (Users, Roles, Permissions), the Audit Log, and the research Projects and Deliverables pages. Literatures and Experiments are still "Coming soon" placeholders, because the backend has no routes for them yet.

## Prerequisites

- **Node.js 22+** and npm. Tested with Node 22.23.
- **Python 3.14** and **pipenv**, for the backend.
- **MySQL 8**, running locally.

The frontend has no mock mode, so you need the backend and database running to log in.

## First-time setup

All paths are relative to the repository root.

### 1. Backend dependencies

```bash
cd code/backend
pipenv install
```

### 2. Backend `.env`

Create `code/backend/.env`. It's gitignored. The backend reads it from the folder it's started in, so it must be in `code/backend`.

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your-mysql-password
DB_NAME=aperio_research_catalog
JWT_SECRET_KEY=at-least-32-characters
JWT_ALGORITHM=HS256
JWT_EXPIRY_TIME=30
```

`JWT_SECRET_KEY` must be at least 32 characters. Generate one with:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

`JWT_EXPIRY_TIME` is in minutes.

### 3. Database

From `code/backend`:

```bash
mysql -u root -p < database/researchinfo/sql/ddl.sql
```

This creates the `aperio_research_catalog` database and its tables.

### 4. Test accounts

The backend doesn't seed any roles or users yet. From `code/backend`, run this to create the three roles the frontend expects and one account per role:

```bash
HASH=$(pipenv run python -c "from pwdlib import PasswordHash; print(PasswordHash.recommended().hash('test1234'))" | tail -1)

mysql -u root -p aperio_research_catalog -e "
INSERT INTO Roles (role_id, role_title, role_description) VALUES
  (1, 'Admin',   'Research and administration pages'),
  (2, 'Auditor', 'Audit log only'),
  (3, 'User',    'Research pages');
INSERT INTO Users (username, password, email, first_name, last_name, role_id) VALUES
  ('testuser',   '$HASH', 'testuser@example.com',   'Test', 'Admin',      1),
  ('auditor',    '$HASH', 'auditor@example.com',    'Test', 'Auditor',    2),
  ('researcher', '$HASH', 'researcher@example.com', 'Test', 'Researcher', 3);"
```

Passwords are stored as Argon2 hashes, so they have to be hashed with the backend's own library. That's what the first line does.

### 5. Frontend dependencies

```bash
cd code/frontend
npm install
```

## Running the app

Use two terminals.

```bash
# Terminal 1: backend on http://localhost:8000 (API docs at /docs)
cd code/backend
pipenv run fastapi dev main.py

# Terminal 2: frontend on http://localhost:5173
cd code/frontend
npm run dev
```

Open http://localhost:5173.

The Vite dev server forwards every `/api/*` request to the backend with the `/api` prefix removed. For example, `/api/auth/login` goes to `http://localhost:8000/auth/login`. This means the browser never makes a cross-origin request, so the backend needs no CORS setup.

## Test accounts

All passwords are `test1234`.

| Username | Role (`role_id`) | Can see |
|---|---|---|
| `testuser` | Admin (1) | Research (Projects, Deliverables, plus the Literatures and Experiments placeholders) and Administration (Users, Roles, Permissions). Can manage projects and deliverables |
| `auditor` | Auditor (2) | Audit Log only. Lands straight on it, with no main menu or side menu |
| `researcher` | Researcher (3) | Research only. Can view projects and manage deliverables, but not create or change projects |

A role that can see exactly one page skips the main menu and goes straight to that page, with no side menu. A user whose `role_id` isn't 1, 2 or 3 sees no feature pages, plus a message to contact an administrator.

The login token only carries a numeric `role_id`. [`src/auth/roles.js`](src/auth/roles.js) maps those IDs to roles, so the IDs in the `Roles` table must match it.

## What to test

### Logging in
- [ ] A wrong username or password shows "Incorrect username or password."
- [ ] An inactive account shows "This account is inactive…". To test, run `UPDATE Users SET is_active = 0 WHERE username = 'researcher';`, then set it back to `1` afterwards.
- [ ] With the backend stopped, logging in shows "Could not reach the server. Is the backend running?"
- [ ] A successful login opens the main menu.

### Roles and pages
Log in as each test account and check:
- [ ] The side menu and the main menu cards show only that role's pages (see the table above).
- [ ] `auditor` lands directly on the Audit Log after logging in, with no side menu. Clicking "Aperio" in the top bar keeps you on the Audit Log.
- [ ] Going straight to a page the role can't see by URL sends you to that role's home: the main menu, or the Audit Log for `auditor`. For example, open `/audit` as `testuser`, or `/admin/users` as `auditor`.
- [ ] Every page has the top bar, with the username, role badge and **Log out**. That includes unknown URLs, which show "Page not found".
- [ ] On a narrow window, the side menu moves behind the ☰ button in the top bar.

### Logging out and sessions
- [ ] **Log out** returns you to the login page, and the token is added to the `InvalidatedTokens` table.
- [ ] After logging out, opening any page redirects to `/login`. After logging back in, you return to the page you asked for.
- [ ] Refreshing the page keeps you logged in.
- [ ] **Expired session:** set `JWT_EXPIRY_TIME=1` in `.env` and restart the backend. Log in, wait over a minute, then refresh. You should see a brief spinner and stay logged in, because the app swaps the expired token for a new one. Set it back to `30` afterwards.
- [ ] **Other tabs:** log in, then open the app in a second tab, which is already logged in. Log out in one tab. The other tab immediately goes to the login page with "You were signed out. Please log in again." Logging back in in one tab logs the other tab in too.

### Look and feel
- [ ] The login page, its error message, the main menu, feature pages and the side menu all use the neo-brutalist style: thick black outlines, hard shadows and yellow highlights.
- [ ] The side menu highlights the current page.
- [ ] Cards lift on hover, and buttons press into their shadow when clicked.
- [ ] Pressing Tab shows a clear black outline around the focused button or link.

### Code checks

```bash
npm run lint     # oxlint
npm run build    # production build into dist/
```

Both should finish without errors. The build's "chunks are larger than 500 kB" warning comes from MUI's bundle size and is expected for now.

## How it's organised

```
src/
  main.jsx               App entry: theme, router, session handling (AuthProvider)
  App.jsx                Routes (built from navigation.js)
  navigation.js          Every page, its section, and which roles can see it
  api/
    client.js            axios instance: adds the token, lists the backend's error codes
    auth.js              login / logout / refresh calls
  observer/
    Subject.js           The observer pattern's Subject: subscribe / unsubscribe / notify
    useSubject.js        Makes a React component an observer of a Subject
  auth/
    sessionStore.js      The login session, as a Subject: the single source of truth for the token
    session.js           login / logout / token renewal: the only code that changes the session
    useAuth.js           useAuth() hook: observes the session store
    AuthProvider.jsx     Installs the 401 handler and renews an expired token at start-up
    roles.js             role_id → role mapping
    tokenStorage.js      Saves the token in localStorage (for the store only) and reads its claims
    ProtectedRoute.jsx   Redirects to /login when logged out
    RequireRole.jsx      Redirects to the main menu when the role can't see a page
  components/
    AppLayout.jsx        Top bar and side menu shared by every logged-in page
    Logo.jsx             The Aperio logo (open door); public/favicon.svg is its favicon version
  pages/                 Login, main menu, placeholder and not-found pages
  theme.js               The app's MUI theme (neo-brutalist)
```

**Observer pattern:** shared state follows the observer pattern. It lives in a *subject* that observers subscribe to, never in a component's own state.
- **Subject:** [`src/observer/Subject.js`](src/observer/Subject.js) is the base class. It keeps a set of observers (plain functions) and calls them all when something changes.
  - `subscribe(observer)` registers an observer and returns a function that unregisters it.
  - `notify(...)` calls every registered observer.
- **The session subject:** the login session is the app's shared state. [`src/auth/sessionStore.js`](src/auth/sessionStore.js) extends `Subject`.
  - It holds `{ token, restoring, endReason }` and saves the token to `localStorage`.
  - It notifies its observers after every change.
- **Who changes it:** only the functions in [`src/auth/session.js`](src/auth/session.js) do: `login`, `logout`, token renewal, and the handler for rejected requests. They update the store, and never tell components directly.
- **Observers:**
  - **Components** call `useAuth()`, which subscribes through `useSubject`, built on React's `useSyncExternalStore`. A component re-renders when the session changes and unsubscribes when it unmounts.
  - **The API client** reads the current token from the store on every request.
  - **Other open tabs:** the store observes them through the browser's `storage` event. When another tab logs in, logs out or renews the token, every tab updates.
- **Adding shared state:** for future shared state, such as a selected project or notifications, create a class that extends `Subject`, give it a bound `getSnapshot` that returns the same object until the state changes, and read it in components with `useSubject(yourStore)`. Don't copy it into component state or a React context.

**How sessions work:**
- The token is saved in `localStorage`, but the app only reads it through the session store.
- When a request fails because the token expired (API code `40102`), the app calls `/auth/refresh` once and resends the request. Concurrent requests share that one refresh.
- Any other 401 ends the session, and the login page explains why.

**Adding a page:**
1. Add an entry to `SECTIONS` in [`src/navigation.js`](src/navigation.js).
2. The side menu, main menu card and route all appear automatically, limited to that section's roles.
3. To build the real page, replace `PlaceholderPage` in [`src/App.jsx`](src/App.jsx) with your component.

**Styling:**
- The whole look is defined in one MUI `createTheme` object, in [`src/theme.js`](src/theme.js):
  - cream background with a dot pattern
  - 3px black outlines and hard offset shadows with no blur
  - square corners
  - yellow, pink and lavender accents
  - the Space Grotesk font (`@fontsource/space-grotesk`)
- Borders, shadows and hover effects are set per component in the theme's `components` section, so pages use ordinary MUI components with no extra styling.
- To restyle a component everywhere, change its entry in `src/theme.js` rather than adding `sx` overrides on individual pages.
- Use `color="primary"` for highlights. The theme draws primary icons in black, because yellow icons on white are too faint.

**Hiding a page is not security.** It only controls what the frontend shows. Every backend endpoint still has to check the caller's permissions.

## Troubleshooting

| Problem | Fix |
|---|---|
| "Could not reach the server" on login | The backend isn't running on port 8000. Start it from `code/backend`. |
| Backend fails at startup with a settings or validation error | `code/backend/.env` is missing, or a value is invalid (for example, `JWT_SECRET_KEY` is shorter than 32 characters). Start the backend from `code/backend`. |
| `pipenv` installs into the wrong environment, or `pipenv run` can't find `fastapi`/`uvicorn` | Your shell sets `VIRTUAL_ENV`, which Anaconda does. Run `export PIPENV_IGNORE_VIRTUALENVS=1`, or add it to `~/.zshrc`, then run `pipenv install` again. |
| `ddl.sql` fails with "BLOB/TEXT column … used in key specification" | You have an old copy of `ddl.sql`. Pull the latest version, where `InvalidatedTokens.token` is a `VARCHAR(512)`. |
| Logged in but no pages are visible | The user's `role_id` isn't 1, 2 or 3. See [`src/auth/roles.js`](src/auth/roles.js). |
| Duplicate-entry error when creating test accounts | They already exist. Delete them, or skip that step. |
