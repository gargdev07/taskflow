# TaskFlow

A small Django task tracker with per-user task lists, priority, optional due dates, and a light/dark theme.

## Requirements

- Python 3.13
- Django 6.1.4 (installed from `requirements.txt`)

## Run locally

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = "replace-with-a-random-local-development-key"
$env:DJANGO_DEBUG = "True"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The default database is SQLite. `DJANGO_SECRET_KEY` is required; the application does not contain a fallback key. `DJANGO_DEBUG` defaults to `False`. Set `DJANGO_ALLOWED_HOSTS` to a comma-separated host list when deploying, for example `tasks.example.com`.

## Checks and tests

```powershell
$env:DJANGO_SECRET_KEY = "test-only-random-key"
$env:DJANGO_DEBUG = "True"
python manage.py check
python manage.py test
```

The tests cover authentication, user data isolation, form validation, POST-only mutations, ownership checks, and CSRF enforcement. GitHub Actions runs the checks on pushes and pull requests.

## Security notes

Use a unique, randomly generated secret from a secret manager in any deployed environment, set `DJANGO_DEBUG=False`, and configure `DJANGO_ALLOWED_HOSTS` for the deployment host. This learning project has not been production-hardened or deployed. Its earlier public commit history contains a development-only Django key; rotate it if it was ever used outside a local demo. No history was rewritten as part of this update.
