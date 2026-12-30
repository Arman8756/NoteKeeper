# NoteKeeper — Django Notes Application

A clean, modern notes management web app built with Django and Bootstrap 5.  
Designed as a **beginner-friendly DevOps learning project** that covers the full pipeline:  
local development → GitHub → Jenkins CI/CD → Docker Hub → AWS EC2.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Features](#features)
3. [Technologies Used](#technologies-used)
4. [Project Structure](#project-structure)
5. [Local Installation](#local-installation)
6. [Running the Application](#running-the-application)
7. [Running Tests](#running-tests)
8. [Docker — Build & Run](#docker--build--run)
9. [CI/CD with Jenkins](#cicd-with-jenkins)
10. [Deploy to AWS EC2](#deploy-to-aws-ec2)
11. [Environment Variables](#environment-variables)

---

## Project Overview

NoteKeeper lets registered users create, view, edit, delete, and search personal notes.  
Every note is private — users can only see and manage their own notes.  
The app is production-ready: it uses Gunicorn as the WSGI server, Whitenoise to serve static files, and reads all secrets from environment variables so nothing sensitive ever ends up in source code or the Docker image.

---

## Features

| Feature | Description |
|---|---|
| User Registration | Sign up with username, email, and password |
| Login / Logout | Session-based authentication via Django's built-in auth |
| Dashboard | Overview of all personal notes with stats |
| Create Note | Rich text area, title, auto-timestamp |
| View Note | Full-page note detail view |
| Edit Note | Pre-filled form, updates `updated_at` automatically |
| Delete Note | Confirmation page before permanent deletion |
| Search Notes | Filter by title or content via URL query `?q=` |
| Access Control | Each user sees only their own notes (enforced at DB level) |
| Responsive UI | Works on desktop and mobile (Bootstrap 5 sidebar) |

---

## Technologies Used

| Layer | Technology |
|---|---|
| Backend | Python 3.11, Django 4.2 |
| Frontend | HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons |
| Database | SQLite (dev) — swappable for PostgreSQL in production |
| WSGI Server | Gunicorn |
| Static Files | Whitenoise |
| Containerisation | Docker |
| CI/CD | Jenkins |
| Registry | Docker Hub |
| Hosting | AWS EC2 |

---

## Project Structure

```
django project for jenkins/
│
├── manage.py                   # Django management utility
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container build instructions
├── .dockerignore               # Files excluded from Docker build context
├── .gitignore                  # Files excluded from Git
├── .env.example                # Template for your .env secrets file
├── Jenkinsfile                 # Jenkins CI/CD pipeline definition
├── README.md                   # This file
│
├── notes_project/              # Django project package
│   ├── __init__.py
│   ├── settings.py             # All settings; reads from environment variables
│   ├── urls.py                 # Root URL router
│   ├── wsgi.py                 # WSGI entry point (used by Gunicorn)
│   └── asgi.py                 # ASGI entry point (future use)
│
└── notesapp/                   # The notes Django application
    ├── __init__.py
    ├── admin.py                # Django admin configuration
    ├── apps.py                 # App configuration
    ├── models.py               # Note database model
    ├── forms.py                # NoteForm and RegisterForm
    ├── views.py                # All view functions (auth + CRUD)
    ├── urls.py                 # App-level URL patterns
    ├── tests.py                # Unit tests (auth, CRUD, search, model)
    ├── static/
    │   ├── css/style.css       # Custom styles
    │   └── js/app.js           # Sidebar toggle + UX helpers
    └── templates/notesapp/
        ├── base.html           # Shared layout (sidebar + navbar)
        ├── login.html
        ├── register.html
        ├── dashboard.html
        ├── note_form.html      # Shared create / edit form
        ├── note_detail.html
        └── note_confirm_delete.html
```

---

## Local Installation

### Prerequisites

- Python 3.10 or higher
- pip
- Git

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/notekeeper.git
cd notekeeper

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # macOS / Linux
# venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Open .env and set your SECRET_KEY, DEBUG=True, ALLOWED_HOSTS=localhost,127.0.0.1

# 5. Apply database migrations (creates db.sqlite3)
python manage.py migrate

# 6. (Optional) Create a superuser for the Django admin panel
python manage.py createsuperuser
```

---

## Running the Application

```bash
# Make sure your virtual environment is active
source venv/bin/activate

# Start the development server
python manage.py runserver
```

Open your browser at **http://127.0.0.1:8000**

- Register a new account or log in.
- The Django admin panel is available at **http://127.0.0.1:8000/admin/**

> **Note:** `runserver` is for local development only. In production the app runs under **Gunicorn** (see Docker section).

---

## Running Tests

```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests with verbose output
python manage.py test notesapp --verbosity=2
```

The test suite covers:

- User registration (valid, duplicate username, password mismatch)
- Login and logout
- Dashboard access control (unauthenticated redirect)
- Note creation, editing, and deletion
- Ownership enforcement (users cannot touch another user's notes)
- Search (matching, empty query, no results)
- Note model (`__str__`, ordering, timestamps)

---

## Docker — Build & Run

### Build the image

```bash
docker build -t notekeeper .
```

### Create a `.env` file with production values

```bash
cp .env.example .env
# Edit .env:
#   SECRET_KEY=<strong-random-key>
#   DEBUG=False
#   ALLOWED_HOSTS=localhost,127.0.0.1
```

### Run the container

```bash
docker run -d \
  --name notekeeper-app \
  -p 8000:8000 \
  --env-file .env \
  notekeeper
```

Open **http://localhost:8000**

> The container runs **Gunicorn** (3 workers) — not `runserver`.  
> Static files are served by **Whitenoise** directly from Gunicorn, so no separate Nginx is needed for a basic deployment.

### Useful Docker commands

```bash
# View running containers
docker ps

# View application logs
docker logs -f notekeeper-app

# Stop and remove the container
docker stop notekeeper-app && docker rm notekeeper-app

# Remove the image
docker rmi notekeeper
```

---

## CI/CD with Jenkins

### How the pipeline works

The `Jenkinsfile` defines five stages:

| Stage | What it does |
|---|---|
| **Checkout** | Pulls the latest code from GitHub |
| **Install Dependencies** | Creates a venv and installs `requirements.txt` |
| **Run Tests** | Runs `python manage.py test` — pipeline stops if tests fail |
| **Build Docker Image** | Builds and tags the Docker image with the Jenkins build number |
| **Push to Docker Hub** | Authenticates and pushes `latest` and versioned tags |
| **Deploy to EC2** | SSH into EC2, pulls the new image, restarts the container |

### Jenkins setup checklist

1. Install Jenkins and add the **Pipeline** and **SSH Agent** plugins.
2. Create a **Pipeline** job pointing to your GitHub repository.
3. Add two credentials in **Manage Jenkins → Credentials**:
   - `DOCKERHUB_CREDENTIALS` — Docker Hub username + password
   - `EC2_SSH_KEY` — your EC2 `.pem` SSH private key
4. Set these environment variables in the pipeline or as global Jenkins properties:
   - `DOCKERHUB_USERNAME` — your Docker Hub username
   - `EC2_HOST` — your EC2 instance's public IP
   - `EC2_USER` — SSH user (`ubuntu` for Ubuntu AMIs, `ec2-user` for Amazon Linux)
5. Push code to GitHub — Jenkins will automatically build, test, and deploy.

---

## Deploy to AWS EC2

### One-time EC2 setup

```bash
# 1. SSH into your EC2 instance
ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP

# 2. Install Docker
sudo apt update && sudo apt install -y docker.io
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker ubuntu   # allow ubuntu user to run docker without sudo
# Log out and back in for group change to take effect

# 3. Create the .env file on EC2
nano /home/ubuntu/.env
# Paste your production environment variables:
#   SECRET_KEY=<strong-random-key>
#   DEBUG=False
#   ALLOWED_HOSTS=YOUR_EC2_PUBLIC_IP,your-domain.com
```

### Manual deployment (without Jenkins)

```bash
docker pull YOUR_DOCKERHUB_USERNAME/notekeeper:latest

docker stop notekeeper-app || true
docker rm   notekeeper-app || true

docker run -d \
  --name notekeeper-app \
  --restart unless-stopped \
  -p 8000:8000 \
  --env-file /home/ubuntu/.env \
  YOUR_DOCKERHUB_USERNAME/notekeeper:latest
```

The app will be reachable at **http://YOUR_EC2_PUBLIC_IP:8000**

> Make sure your EC2 Security Group has an **inbound rule** allowing TCP on port **8000** from `0.0.0.0/0` (or your IP).

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `SECRET_KEY` | Yes (prod) | insecure default | Django cryptographic key |
| `DEBUG` | No | `True` | Set `False` in production |
| `ALLOWED_HOSTS` | Yes (prod) | `localhost,127.0.0.1` | Comma-separated hostnames |

Generate a secure secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## Important File Reference

| File | Purpose |
|---|---|
| `manage.py` | Django CLI — run commands like `migrate`, `test`, `createsuperuser` |
| `requirements.txt` | Lists every Python package the app needs |
| `Dockerfile` | Instructions for building the production Docker image |
| `.dockerignore` | Keeps the image small by excluding dev files from the build |
| `.gitignore` | Prevents secrets, caches, and local databases from being committed |
| `.env.example` | Template showing which environment variables must be set |
| `Jenkinsfile` | Declarative pipeline: test → build → push → deploy |
| `notesapp/tests.py` | Django unit tests run in the CI pipeline |
| `notes_project/settings.py` | Central Django configuration; reads secrets from environment |

---

*Built for learning DevOps: GitHub → Jenkins → Docker Hub → AWS EC2.*
