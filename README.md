# 🏋️ Gym Management System

A simple, clean Gym Management web app built with **Python (Flask)**, **SQLAlchemy**, and a **Bootstrap 5** frontend.

## Features
- Admin login (session-based auth)
- Dashboard with live stats (members, trainers, plans)
- Member management (add / edit / delete, assign plan + trainer)
- Trainer management
- Membership plan management (with pricing & duration)
- SQLite database (auto-created on first run, pre-seeded with sample plans & trainers)

## Project Structure
```
gym-management/
├── app.py                  # Flask application (routes, models, logic)
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker image definition
├── docker-compose.yml      # One-command deployment
├── .dockerignore
├── templates/              # Jinja2 HTML templates
│   ├── base.html
│   ├── login.html
│   ├── index.html
│   ├── members.html
│   ├── add_member.html
│   ├── trainers.html
│   └── plans.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## Default Login
| Username | Password |
|----------|----------|
| admin    | admin123 |

You can change these via environment variables (see below).

---

## 🐳 Running with Docker

### Option 1: Docker Compose (recommended)
This builds the image and runs the container in one step, with a persistent volume for the database.

```bash
# from inside the gym-management folder
docker-compose up --build
```

App will be available at: **http://localhost:5000**

Stop it with:
```bash
docker-compose down
```

### Option 2: Plain Docker commands

**1. Build the image**
```bash
docker build -t gym-management:latest .
```

**2. Run the container**
```bash
docker run -d \
  --name gym-management \
  -p 5000:5000 \
  -e SECRET_KEY=your-secret-key \
  -e ADMIN_USERNAME=admin \
  -e ADMIN_PASSWORD=admin123 \
  -v gym_data:/app/data \
  gym-management:latest
```

**3. Open the app**
Visit **http://localhost:5000** in your browser.

**4. View logs**
```bash
docker logs -f gym-management
```

**5. Stop / remove**
```bash
docker stop gym-management
docker rm gym-management
```

---

## ⚙️ Environment Variables
| Variable        | Default                    | Description                          |
|-----------------|-----------------------------|---------------------------------------|
| `SECRET_KEY`     | `change-this-secret-key`    | Flask session secret (change in prod) |
| `ADMIN_USERNAME` | `admin`                     | Login username                        |
| `ADMIN_PASSWORD` | `admin123`                  | Login password                        |
| `DATABASE_URL`   | `sqlite:////app/data/gym.db`| SQLAlchemy database URI               |

---

## 💻 Running Locally without Docker
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Visit **http://localhost:5000**

---

## Notes
- The container runs as a non-root user (`gymuser`) for better security.
- The app uses **Gunicorn** in the Docker image for production-ready serving (2 workers by default).
- Database data is persisted using a named Docker volume (`gym_data`) so it survives container restarts.
- To reset all data, remove the volume: `docker volume rm gym-management_gym_data` (name may vary — check with `docker volume ls`).
