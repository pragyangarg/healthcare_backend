# Healthcare Backend

A Django + Django REST Framework backend for a healthcare application: user
registration/login with JWT auth, and CRUD APIs for patients, doctors, and
patient-doctor assignments.

## Stack

- Django 6.1 + Django REST Framework
- PostgreSQL
- `djangorestframework-simplejwt` for JWT auth
- `python-decouple` for environment-based configuration
- `django-cors-headers`, `django-filter`

## Project layout

```
healthcare_backend/
├── healthcare_backend/   # project settings, root urls
├── core/                 # shared permissions, pagination, exception handler
├── accounts/             # custom User model, register/login
├── patients/             # Patient model + CRUD
├── doctors/               # Doctor model + CRUD
├── mappings/              # PatientDoctorMapping model + endpoints
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── postman_collection.json
```

## Design decisions worth knowing

- **Custom `User` model** (`accounts.User`) uses `email` as the login field
  (`USERNAME_FIELD`) instead of a username, per the assignment's
  "register with name, email, password" spec. Because of this, simplejwt's
  built-in `TokenObtainPairView` already accepts `email` + `password` with
  no extra code — `LoginView` just adds a friendlier response shape.
- **Patients are private to their creator.** `GET /api/patients/` and the
  detail/update/delete routes are always scoped to `request.user` — this
  matches the spec ("Retrieve all patients created by the authenticated
  user") and means a patient owned by someone else 404s rather than 403s,
  so an id doesn't leak whether it exists.
- **Doctors are shared, but only editable by their creator.** Any
  authenticated user can list/view all doctors (a directory of doctors is
  useful hospital-wide), but only the user who added a given doctor can
  `PUT`/`DELETE` it (`IsOwnerOrReadOnly`).
- **Mappings** can only be created between a doctor and a patient *you*
  created (checked in `PatientDoctorMappingSerializer.validate_patient`),
  and a `(patient, doctor)` pair is unique at the DB level. The spec's
  `/api/mappings/<id>/` is overloaded — GET takes a patient id ("doctors
  assigned to this patient") and DELETE takes a mapping id — so both are
  implemented on the same route (`PatientMappingDetailView`), matching the
  assignment exactly.
- **Consistent error envelope.** A custom DRF exception handler
  (`core/exceptions.py`) wraps every error response — validation errors,
  auth failures, 404s, 500s — in the same
  `{"success": false, "message": ..., "errors": ...}` shape.
- **Sensitive config never hard-coded.** `SECRET_KEY`, DB credentials, JWT
  lifetimes, and CORS settings are all read from environment variables via
  `python-decouple` (see `.env.example`).

## Setup

### Option A — Docker (fastest)

```bash
cp .env.example .env          # edit DB_PASSWORD / SECRET_KEY as you like
docker compose up --build
```

This starts Postgres and the app, runs migrations automatically, and
serves the API at `http://localhost:8000/`.

### Option B — Local virtualenv

Requires a running PostgreSQL server.

```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows

pip install -r requirements.txt

cp .env.example .env
# edit .env: set DB_NAME/DB_USER/DB_PASSWORD/DB_HOST/DB_PORT to match
# a Postgres database you've created, e.g.:
#   createdb healthcare_db

python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```

The API is now at `http://127.0.0.1:8000/`.

### Running tests

```bash
python manage.py test
```

20 tests cover registration/login, patient ownership isolation, doctor
shared-read/owner-write permissions, and the full mapping lifecycle
(assignment, duplicate prevention, per-patient lookup, deletion).

## API reference

All endpoints are prefixed with `/api/`. Authenticated endpoints expect
`Authorization: Bearer <access_token>`.

### Auth

| Method | Endpoint | Auth | Body |
|---|---|---|---|
| POST | `/api/auth/register/` | none | `name`, `email`, `password`, `password2` |
| POST | `/api/auth/login/` | none | `email`, `password` → returns `access` + `refresh` tokens |
| POST | `/api/auth/refresh/` | none | `refresh` → returns a new `access` token |

### Patients (scoped to the authenticated user)

| Method | Endpoint | Body |
|---|---|---|
| POST | `/api/patients/` | `first_name`, `last_name`, `date_of_birth`, `gender` (`M`/`F`/`O`), `phone_number`, `address`, `medical_history` |
| GET | `/api/patients/` | — (paginated, only your own patients) |
| GET | `/api/patients/<id>/` | — |
| PUT | `/api/patients/<id>/` | same fields as create |
| DELETE | `/api/patients/<id>/` | — |

### Doctors (readable by anyone authenticated, writable by creator only)

| Method | Endpoint | Body |
|---|---|---|
| POST | `/api/doctors/` | `first_name`, `last_name`, `specialization`, `email`, `phone_number`, `years_of_experience` |
| GET | `/api/doctors/` | — (paginated; `?specialization=` filter supported) |
| GET | `/api/doctors/<id>/` | — |
| PUT | `/api/doctors/<id>/` | same fields as create (creator only) |
| DELETE | `/api/doctors/<id>/` | creator only |

### Patient-Doctor mappings

| Method | Endpoint | Notes |
|---|---|---|
| POST | `/api/mappings/` | body: `patient`, `doctor`, optional `notes`. Patient must be one you created. |
| GET | `/api/mappings/` | all mappings for patients you created |
| GET | `/api/mappings/<patient_id>/` | all doctors assigned to that patient |
| DELETE | `/api/mappings/<id>/` | `<id>` here is the **mapping's** id, not the patient's |

## Testing with Postman

Import `postman_collection.json`. It's organized into Auth / Patients /
Doctors / Mappings folders, and the Login/Create requests automatically
save the access token and created ids (`patient_id`, `doctor_id`,
`mapping_id`) into collection variables, so you can run requests in order
without copy-pasting ids by hand.

## Admin site

`/admin/` is enabled with all four models registered, useful for quickly
inspecting data while testing. Create an admin user with
`python manage.py createsuperuser`.
