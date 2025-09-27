# Swift Backend

A scalable Django REST API backend for user management, authentication, and asynchronous notifications

## Features
- **Custom User Model**: Email-based authentication, roles (Admin, Merchant, Customer, Dispute Manager), and user profile with KYC.
- **JWT Authentication**: Secure login and session management using `rest_framework_simplejwt`.
- **Admin Controls**: User listing, detail, update, soft delete (deactivation), and reactivation endpoints.
- **Password Reset**: Secure token-based password reset via Redis and email notifications.
- **Celery Integration**: Asynchronous email notifications for registration, password reset, and password change.
- **Redis Integration**: Fast token and OTP management for password resets and other flows.
- **Environment Config**: Sensitive settings managed via `.env` and `python-decouple`.

## Project Structure
```
Swift_backend/
├── manage.py
├── service/
│   ├── celery_task.py
│   └── redis_service.py
├── swift_api/
│   ├── asgi.py
│   ├── celery.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── __init__.py
├── users/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
└── .env
```

## Setup & Installation
1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd swift_backend
   ```
2. **Create and activate a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure environment variables**
   - Copy `.env.example` to `.env` and fill in your secrets.
5. **Apply migrations**
   ```bash
   python manage.py migrate
   ```
6. **Run the development server**
   ```bash
   python manage.py runserver
   ```
7. **Start Celery worker**
   ```bash
   celery -A swift_api worker --loglevel=info
   ```

## API Endpoints
All endpoints are prefixed with `/api/users/`

### Authentication & User
- `POST /api/users/register/` — Register a new user
- `POST /api/users/login/` — Login and receive JWT tokens
- `GET /api/users/profile/` — Get current user profile
- `PATCH /api/users/update-profile/` — Update user profile
- `POST /api/users/forgot-password/` — Request password reset
- `POST /api/users/reset-password/` — Reset password with token

### Admin Endpoints
- `GET /api/users/admin/users/` — List all users
- `GET /api/users/admin/users/<id>/` — Get user details
- `PATCH /api/users/admin/users/<id>/` — Update user details
- `DELETE /api/users/admin/users/<id>/` — Deactivate user (soft delete)
- `POST /api/users/admin/users/<id>/reactivate/` — Reactivate user

## Testing
Run all tests:
```bash
python manage.py test users
```

## Documentation
- Models, serializers, and views are documented in code with comments.
- For API usage, see endpoint descriptions above.
- Celery and Redis integration details are in `service/`.

