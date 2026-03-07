# QR Virtual Queue System - Backend Setup Guide

## Prerequisites
- Python 3.9+
- MySQL Server 8.0+
- pip package manager

## Installation Steps

### 1. Clone & Setup Virtual Environment
```bash
cd d:\QR_project\backend
python -m venv venv
source venv/Scripts/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in `backend/app/`:

```env
# Database Configuration
DB_USER=root
DB_PASSWORD=your_password_here
DB_NAME=QR_fileatt
DB_PORT=3306

# JWT Secret (use a strong random value)
SECRET_KEY=your_super_secret_key_change_this_in_production_min_32_chars

# Optional: Environment
ENVIRONMENT=development
```

### 4. Database Setup
```bash
# Create database
mysql -u root -p

# In MySQL shell:
CREATE DATABASE IF NOT EXISTS QR_fileatt CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE QR_fileatt;

# The app will auto-create tables on first run via SQLAlchemy
```

### 5. Run the Application
```bash
cd backend/app
python main.py

# Server will start at http://localhost:8000
# API docs available at http://localhost:8000/docs
```

## Database Schema

### Automatic Table Creation
SQLAlchemy will automatically create tables on first run:
- `services` - Service information and auth
- `tokens` - JWT session tokens
- `counters` - Staff service counters
- `tickets` - Queued tickets

### Manual Migration (if needed)
If using Alembic for version control:

```bash
# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial schema"

# Apply migration
alembic upgrade head
```

## New Database Fields Added

The following fields have been added to the `tickets` table:
```sql
ALTER TABLE tickets ADD COLUMN processed BOOLEAN DEFAULT FALSE;
ALTER TABLE tickets ADD COLUMN processed_at DATETIME NULL;
ALTER TABLE tickets ADD COLUMN called_at DATETIME NULL;
ALTER TABLE tickets ADD COLUMN completed_at DATETIME NULL;
ALTER TABLE tickets MODIFY COLUMN client_id VARCHAR(36);
```

If you already have tables, backup your data and run these migrations.

## Project Structure
```
backend/
├── app/
│   ├── models/           # SQLAlchemy ORM models
│   ├── routes/           # API endpoints
│   ├── services/         # Business logic
│   ├── repositories/     # Database access
│   ├── schemas/          # Pydantic data validation
│   ├── websocket/        # WebSocket manager
│   ├── main.py          # FastAPI app
│   └── database.py      # DB config
└── requirements.txt     # Python dependencies
```

## API Endpoints Summary

### Authentication
- `POST /auth/login` - Staff login
- `POST /auth/signup` - Create new service
- `POST /auth/logout` - Client logout

### QR Code
- `GET /qr/{service_id}` - Get service info from QR scan
- `POST /qr/generate` - Generate new QR code

### Tickets
- `POST /tickets/online` - Create online ticket
- `POST /tickets/manual` - Create manual ticket
- `POST /tickets/call_next` - Call next ticket
- `GET /{ticket_id}/estimation` - Get wait time estimation

### WebSocket
- `WS /ws/service/{service_id}/client/{client_id}` - Real-time queue updates

### Counters
- `POST /counters/` - Create counter
- `GET /counters/service/{service_id}` - List counters
- `DELETE /counters/{counter_id}` - Delete counter

### Staff Operations
- `GET /staff/service/{service_id}/tickets` - Get tickets by status
- `GET /staff/service/{service_id}/stats` - Queue statistics
- `POST /staff/tickets/{ticket_id}/complete` - Mark ticket completed
- `POST /staff/tickets/{ticket_id}/cancel` - Cancel ticket

## Testing

### Using Swagger UI
1. Go to `http://localhost:8000/docs`
2. Click "Try it out" on any endpoint
3. Fill in parameters and test

### Using cURL
```bash
# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"bank@service.com","password":"password123"}'

# Scan QR
curl http://localhost:8000/qr/550e8400-e29b-41d4-a716-446655440000

# Create ticket
curl -X POST http://localhost:8000/tickets/online \
  -H "Content-Type: application/json" \
  -d '{
    "service_id":"550e8400-e29b-41d4-a716-446655440000",
    "client_id":"client_123",
    "client_name":"John Doe"
  }'
```

## Troubleshooting

### Database Connection Error
- Ensure MySQL is running
- Check `.env` credentials match MySQL setup
- Verify database `QR_fileatt` exists

### Module Not Found
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Port Already in Use
```bash
# Change port in main.py or kill process
uvicorn main:app --port 8001
```

### WebSocket Connection Failed
- Ensure client connects with full service_id (UUID format)
- Check WebSocket URL format: `ws://localhost:8000/ws/service/{service_id}/client/{client_id}`

## Performance & Production Notes

### Before Production:
1. ✅ Use bcrypt instead of SHA256 for passwords
2. ✅ Set `echo=False` in database config (turn off SQL logging)
3. ✅ Add rate limiting middleware
4. ✅ Enable HTTPS only
5. ✅ Use connection pooling
6. ✅ Add proper logging
7. ✅ Set stronger SECRET_KEY
8. ✅ Enable CORS only for trusted domains

### Database Optimization:
```sql
-- Add indexes for better performance
CREATE INDEX idx_ticket_service_status ON tickets(service_id, status);
CREATE INDEX idx_ticket_created_at ON tickets(created_at);
CREATE INDEX idx_counter_service_id ON counters(service_id);
```

## Support

For issues or questions, check:
- API Documentation: `/docs`
- Error responses in terminal
- Database logs in MySQL
