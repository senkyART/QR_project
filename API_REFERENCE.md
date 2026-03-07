# 📚 QR Virtual Queue System - Complete API Reference

## Base URL
```
http://localhost:8000
```

## Authentication Header
All protected endpoints require:
```
Authorization: Bearer {access_token}
```

---

## 🔐 Authentication Endpoints

### 1. Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "bank@service.com",
  "password": "secure_password"
}

Response 200:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}

Response 404:
{
  "detail": "Service non trouvé"
}
```

### 2. Signup
```http
POST /auth/signup
Content-Type: application/json

{
  "name": "Bank Paris Central",
  "email": "bank@service.com",
  "password": "password123",
  "category": "bank"
}

Response 200:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Logout
```http
POST /auth/logout

Response 200:
{
  "detail": "Logout effectué côté client"
}
```

---

## 🔍 QR Code Endpoints

### 1. Scan QR - Get Service Info
```http
GET /qr/550e8400-e29b-41d4-a716-446655440000

Response 200:
{
  "service_id": "550e8400-e29b-41d4-a716-446655440000",
  "service_name": "Bank Paris Central",
  "category": "bank",
  "current_queue_length": 12,
  "average_wait_minutes": 8.5
}
```

### 2. Generate QR Code
```http
POST /qr/generate
Content-Type: application/json

{
  "service_id": "550e8400-e29b-41d4-a716-446655440000"
}

Response 200:
{
  "qr_code_base64": "iVBORw0KGgoAAAANSUhEUgAAAAUA...",
  "service_id": "550e8400-e29b-41d4-a716-446655440000",
  "generated_at": "2026-03-16T10:30:45.123456Z",
  "expires_at": "2026-03-17T00:00:00Z"
}
```

---

## 🎫 Ticket Endpoints

### 1. Create Online Ticket (via QR)
```http
POST /tickets/online
Content-Type: application/json

{
  "service_id": "550e8400-e29b-41d4-a716-446655440000",
  "client_id": "client_uuid_12345",
  "client_name": "John Doe"
}

Response 200:
{
  "ticket_id": 42,
  "ticket_number": 42,
  "service_id": "550e8400-e29b-41d4-a716-446655440000",
  "client_name": "John Doe",
  "source": "qr",
  "status": "waiting",
  "position_in_queue": 5,
  "estimated_wait_minutes": 12.3,
  "created_at": "2026-03-16T10:30:45Z",
  "message": "Ticket créé avec succès"
}

Response 400:
{
  "detail": "Limite quotidienne atteinte (3 tickets par jour)"
}
```

### 2. Create Manual Ticket (by Staff)
```http
POST /tickets/manual
Content-Type: application/json

{
  "service_id": "550e8400-e29b-41d4-a716-446655440000",
  "client_name": "Jane Smith"
}

Response 200:
{
  "ticket_id": 43,
  "ticket_number": 43,
  "service_id": "550e8400-e29b-41d4-a716-446655440000",
  "client_name": "Jane Smith",
  "source": "manual",
  "status": "waiting",
  "created_at": "2026-03-16T10:31:00Z",
  "message": "Ticket créé par secrétaire"
}
```

### 3. Call Next Ticket (Multi-Counter)
```http
POST /tickets/call_next
Content-Type: application/json

{
  "service_id": "550e8400-e29b-41d4-a716-446655440000",
  "counter_id": 1
}

Response 200:
{
  "message": "Ticket appelé",
  "ticket_id": 42,
  "ticket_number": 42,
  "client_name": "John Doe",
  "counter_id": 1,
  "called_at": "2026-03-16T10:35:20Z"
}

Response 404:
{
  "detail": "Pas de ticket en attente"
}
```

### 4. Get Ticket Estimation
```http
GET /tickets/42/estimation?service_id=550e8400-e29b-41d4-a716-446655440000

Response 200:
{
  "ticket_id": 42,
  "position_in_queue": 3,
  "estimated_wait_minutes": 15.5,
  "average_service_time": 5.2
}

Response 404:
{
  "detail": "Ticket non trouvé ou déjà traité"
}
```

---

## 🔌 WebSocket Endpoint

### Real-Time Queue Updates
```
WS ws://localhost:8000/ws/service/{service_id}/client/{client_id}

Messages received:

1. Ticket Created Event:
{
  "event": "ticket_created",
  "client_name": "John Doe",
  "ticket_id": 42,
  "ticket_number": 42,
  "your_turn": false,
  "position_in_queue": 5,
  "people_ahead": 4,
  "estimated_wait_minutes": 12.3,
  "message": "Votre ticket a été créé"
}

2. Queue Updated Event:
{
  "event": "queue_updated",
  "ticket_id": 42,
  "your_turn": false,
  "position_in_queue": 4,
  "people_ahead": 3,
  "estimated_wait_minutes": 8.5,
  "message": "Mise à jour de la file"
}

3. Your Turn Event:
{
  "event": "your_turn",
  "ticket_id": 42,
  "ticket_number": 42,
  "your_turn": true,
  "counter_id": 1,
  "counter_name": "Counter A",
  "people_ahead": 0,
  "message": "C'est votre tour ! Allez au guichet A"
}
```

---

## 🏪 Counter Management Endpoints

### 1. Create Counter
```http
POST /counters/
Content-Type: application/json

{
  "service_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Counter A"
}

Response 200:
{
  "id": 1,
  "name": "Counter A",
  "service_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 2. List Service Counters
```http
GET /counters/service/550e8400-e29b-41d4-a716-446655440000

Response 200:
[
  {
    "id": 1,
    "name": "Counter A",
    "service_id": "550e8400-e29b-41d4-a716-446655440000"
  },
  {
    "id": 2,
    "name": "Counter B",
    "service_id": "550e8400-e29b-41d4-a716-446655440000"
  }
]
```

### 3. Delete Counter
```http
DELETE /counters/1

Response 200:
{
  "message": "Counter deleted successfully"
}
```

---

## 👨‍💼 Staff Operations Endpoints

### 1. Get Service Tickets (by Status)
```http
GET /staff/service/550e8400-e29b-41d4-a716-446655440000/tickets?status=waiting

Query Parameters:
- status: "waiting" | "called" | "completed" | "cancelled" (optional)

Response 200:
[
  {
    "id": 42,
    "number": 42,
    "client_name": "John Doe",
    "status": "waiting",
    "source": "qr",
    "counter_id": null,
    "created_at": "2026-03-16T10:30:45Z"
  }
]
```

### 2. Get Queue Statistics
```http
GET /staff/service/550e8400-e29b-41d4-a716-446655440000/stats

Response 200:
{
  "total_waiting": 12,
  "total_called": 2,
  "total_completed": 45,
  "average_service_time_minutes": 5.2
}
```

### 3. Complete Ticket
```http
POST /staff/tickets/42/complete

Response 200:
{
  "message": "Ticket marked as completed",
  "ticket_id": 42,
  "ticket_number": 42,
  "completed_at": "2026-03-16T10:40:10Z"
}
```

### 4. Cancel Ticket
```http
POST /staff/tickets/42/cancel

Response 200:
{
  "message": "Ticket cancelled",
  "ticket_id": 42,
  "ticket_number": 42
}

Response 400:
{
  "detail": "Cannot cancel a completed ticket"
}
```

---

## ❌ Common Error Responses

### 400 Bad Request
```json
{
  "detail": "Limite quotidienne atteinte (3 tickets par jour)"
}
```

### 404 Not Found
```json
{
  "detail": "Service not found"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid credentials"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## 📊 Data Models

### Ticket Status Transitions
```
waiting → called → completed
            ↓
          cancelled
```

### Service Categories
- `bank` - Bank
- `hotel` - Hotel
- `hospital` - Hospital
- `pharmacie` - Pharmacy
- `other` - Other

---

## 🧪 Quick Test Commands

```bash
# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"bank@service.com","password":"password123"}'

# Scan QR
curl http://localhost:8000/qr/550e8400-e29b-41d4-a716-446655440000

# Create online ticket
curl -X POST http://localhost:8000/tickets/online \
  -H "Content-Type: application/json" \
  -d '{
    "service_id":"550e8400-e29b-41d4-a716-446655440000",
    "client_id":"client_123",
    "client_name":"Test User"
  }'

# Call next ticket
curl -X POST http://localhost:8000/tickets/call_next \
  -H "Content-Type: application/json" \
  -d '{
    "service_id":"550e8400-e29b-41d4-a716-446655440000",
    "counter_id":1
  }'
```

---

## 📖 Additional Resources

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json
