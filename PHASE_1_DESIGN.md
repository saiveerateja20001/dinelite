# ClassyBites - Phase 1: Application Design

## 1. PROJECT FOLDER STRUCTURE

```
classybites/
├── README.md
├── CONTRIBUTING.md
├── .gitignore
│
├── frontend/                           # React SPA
│   ├── public/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Menu.jsx
│   │   │   ├── Cart.jsx
│   │   │   └── OrderTracking.jsx
│   │   ├── components/
│   │   │   ├── NavBar.jsx
│   │   │   ├── MenuCard.jsx
│   │   │   └── OrderStatus.jsx
│   │   ├── hooks/
│   │   │   └── useTheme.js
│   │   ├── services/
│   │   │   ├── api.js              # API client (calls gateway)
│   │   │   └── cartService.js       # Local cart state
│   │   ├── App.jsx
│   │   └── index.css                # Tailwind imports
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── .dockerignore
│   └── Dockerfile
│
├── backend/
│   ├── menu-service/
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py              # FastAPI app entry
│   │   │   ├── config.py            # Config from env vars
│   │   │   ├── logger.py            # Structured logging
│   │   │   ├── database.py          # SQLAlchemy connection
│   │   │   │
│   │   │   ├── models/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── menu_item.py     # SQLAlchemy model
│   │   │   │   └── category.py       # SQLAlchemy model (v2)
│   │   │   │
│   │   │   ├── schemas/
│   │   │   │   ├── __init__.py
│   │   │   │   └── menu.py          # Pydantic schemas
│   │   │   │
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── health.py        # /health, /readiness
│   │   │   │   └── menu.py          # GET /menu, POST /menu (admin)
│   │   │   │
│   │   │   └── dependencies/
│   │   │       ├── __init__.py
│   │   │       └── db.py            # DB session dependency
│   │   │
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── test_health.py
│   │   │   └── test_menu.py
│   │   │
│   │   ├── requirements.txt
│   │   ├── .dockerignore
│   │   ├── Dockerfile
│   │   └── pytest.ini
│   │
│   ├── order-service/
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py              # FastAPI app entry
│   │   │   ├── config.py            # Config from env vars
│   │   │   ├── logger.py            # Structured logging
│   │   │   ├── database.py          # SQLAlchemy connection
│   │   │   │
│   │   │   ├── models/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── order.py         # SQLAlchemy model
│   │   │   │   └── order_item.py    # SQLAlchemy model
│   │   │   │
│   │   │   ├── schemas/
│   │   │   │   ├── __init__.py
│   │   │   │   └── order.py         # Pydantic schemas
│   │   │   │
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── health.py        # /health, /readiness
│   │   │   │   └── orders.py        # POST /orders, GET /orders/{id}
│   │   │   │
│   │   │   ├── services/
│   │   │   │   ├── __init__.py
│   │   │   │   └── menu_client.py   # Call to menu-service
│   │   │   │
│   │   │   ├── dependencies/
│   │   │   │   ├── __init__.py
│   │   │   │   └── db.py            # DB session dependency
│   │   │   │
│   │   │   ├── tests/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── test_health.py
│   │   │   │   └── test_orders.py
│   │   │   │
│   │   │   ├── requirements.txt
│   │   │   ├── .dockerignore
│   │   │   ├── Dockerfile
│   │   │   └── pytest.ini
│   │
│   └── shared/                       # Shared utilities (optional)
│       ├── __init__.py
│       └── exceptions.py
│
├── gateway/                           # NGINX API Gateway
│   ├── nginx.conf
│   ├── Dockerfile
│   └── .dockerignore
│
├── k8s/                               # Kubernetes manifests
│   ├── namespace.yaml
│   ├── configmaps/
│   │   ├── menu-service-config.yaml
│   │   └── order-service-config.yaml
│   ├── secrets/
│   │   ├── db-secret.yaml            # Sealed/encrypted
│   │   └── menu-service-secret.yaml
│   ├── menu-service/
│   │   ├── deployment.yaml
│   │   └── service.yaml
│   ├── order-service/
│   │   ├── deployment.yaml
│   │   └── service.yaml
│   ├── postgres/
│   │   ├── statefulset.yaml
│   │   ├── service.yaml
│   │   └── pvc.yaml
│   ├── gateway/
│   │   ├── deployment.yaml
│   │   └── service.yaml
│   └── ingress.yaml
│
├── helm/
│   ├── classybites-chart/
│   │   ├── Chart.yaml
│   │   ├── values.yaml
│   │   ├── values-dev.yaml
│   │   ├── values-prod.yaml
│   │   ├── templates/
│   │   │   ├── namespace.yaml
│   │   │   ├── menu-service/
│   │   │   ├── order-service/
│   │   │   ├── gateway/
│   │   │   ├── postgres/
│   │   │   └── ingress.yaml
│   │   └── charts/                   # Subcharts if needed
│   │
│   └── scripts/
│       ├── helm-deploy.sh
│       └── helm-values-update.sh
│
├── .github/
│   ├── workflows/
│   │   ├── pr-checks.yml            # Lint, test, SAST, build, security scan
│   │   ├── release.yml              # Push to registry, update Helm
│   │   ├── deploy-staging.yml       # Deploy to staging (GitOps)
│   │   ├── deploy-prod.yml          # Deploy to prod (approval)
│   │   └── dast-scan.yml            # OWASP ZAP
│   │
│   └── dependabot.yml               # Dependency updates
│
├── scripts/
│   ├── local-dev-setup.sh           # Initialize local environment
│   ├── docker-build.sh              # Build all images locally
│   ├── k8s-deploy.sh                # Deploy to Kubernetes
│   └── cleanup.sh                   # Cleanup resources
│
├── docs/
│   ├── API.md                       # API documentation
│   ├── ARCHITECTURE.md
│   ├── DEPLOYMENT.md
│   ├── AWS_MIGRATION.md
│   └── TROUBLESHOOTING.md
│
├── docker-compose.yml               # Local development
├── .env.example                     # Template for env vars
└── LICENSE
```

---

## 2. BACKEND API DESIGN

### 2.1 Service Boundaries

#### **Menu Service**
- Manages menu items and categories
- Read-heavy
- No inter-service dependencies

**Ports:**
- `8001` - Development
- `8080` - Container/Production

**Base URL:** `http://menu-service:8080`

**Endpoints (Version 1):**

```
GET    /health                     → { "status": "healthy" }
GET    /readiness                  → { "ready": true }

GET    /menu                       → List all menu items with prices
POST   /menu                       → Create menu item (admin only)
GET    /menu/{item_id}             → Get item details
PUT    /menu/{item_id}             → Update item (admin only)
DELETE /menu/{item_id}             → Delete item (admin only)
```

**Future (Version 2):**
```
GET    /categories                 → List all categories
POST   /categories                 → Create category
GET    /categories/{cat_id}/items  → Items in category
```

---

#### **Order Service**
- Manages order creation, tracking, and updates
- Calls menu-service to validate items
- Read-write operations

**Ports:**
- `8002` - Development
- `8080` - Container/Production

**Base URL:** `http://order-service:8080`

**Endpoints (Version 1):**

```
GET    /health                     → { "status": "healthy" }
GET    /readiness                  → { "ready": true }

POST   /orders                      → Create new order
       Request:
       {
         "items": [
           { "menu_item_id": 1, "quantity": 2 },
           { "menu_item_id": 3, "quantity": 1 }
         ],
         "customer_name": "John Doe"
       }
       Response:
       {
         "order_id": "ORD-001",
         "status": "pending",
         "total_price": 45.99,
         "created_at": "2026-02-23T10:30:00Z"
       }

GET    /orders/{order_id}          → Get order details
       Response:
       {
         "order_id": "ORD-001",
         "status": "pending",
         "items": [...],
         "total_price": 45.99,
         "customer_name": "John Doe",
         "created_at": "2026-02-23T10:30:00Z"
       }
```

**Future (Version 2):**
```
PUT    /orders/{order_id}/status   → Update order status (admin)
       { "status": "preparing" | "ready" }

GET    /orders?status=pending      → Filter orders by status
```

---

### 2.2 Frontend Routes

```
Browser URL                    Component          Action
/                              Menu               Display menu items, add to cart
/cart                          Cart               Review cart, place order
/order/{order_id}              OrderTracking      Check order status
```

---

### 2.3 API Gateway (NGINX)

Routes requests to backend services:

```
Client Request          Gateway Routes To              Path Rewrite
GET /api/menu           http://menu-service:8080       /menu
POST /api/menu          http://menu-service:8080       /menu
GET /api/orders/*       http://order-service:8080      /orders/*
POST /api/orders        http://order-service:8080      /orders
```

Gateway is optional but **recommended** for:
- Centralized request/response logging
- Rate limiting (future)
- Request validation
- Cross-origin resource sharing (CORS)

---

## 3. DATABASE SCHEMA (VERSION 1)

### PostgreSQL Database: `classybites_db`

```sql
-- ============================================
-- MENU_ITEMS Table (Menu Service)
-- ============================================
CREATE TABLE menu_items (
    id SERIAL PRIMARY KEY,
    
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    
    available BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================
-- ORDERS Table (Order Service)
-- ============================================
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    
    order_id VARCHAR(20) NOT NULL UNIQUE,  -- ORD-001, ORD-002, etc.
    customer_name VARCHAR(255) NOT NULL,
    
    status VARCHAR(20) DEFAULT 'pending',  -- pending
    -- Future: 'preparing', 'ready', 'completed'
    
    total_price DECIMAL(10, 2) NOT NULL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================
-- ORDER_ITEMS Table (Join Table)
-- ============================================
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    
    order_id INT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    menu_item_id INT NOT NULL,  -- Foreign key reference to menu_items
    
    quantity INT NOT NULL,
    price_at_order DECIMAL(10, 2) NOT NULL,  -- Snapshot of price
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- Indexes for Performance
-- ============================================
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_created_at ON orders(created_at);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
```

### Database User & Permissions

```sql
-- Create dedicated app user (non-root)
CREATE USER classybites_app WITH PASSWORD 'secure_password';

-- Grant permissions for menu-service
GRANT SELECT, INSERT, UPDATE ON menu_items TO classybites_app;

-- Grant permissions for order-service
GRANT SELECT, INSERT, UPDATE ON orders, order_items TO classybites_app;
GRANT USAGE, SELECT ON SEQUENCE orders_id_seq, order_items_id_seq TO classybites_app;
```

---

## 4. ENVIRONMENT VARIABLE DESIGN

### Naming Convention
- `APP_ENV` - Application environment (dev, staging, prod)
- `SERVICE_NAME` - Service identifier (menu-service, order-service)
- `SERVICE_PORT` - Service port (for liveness/readiness checks)
- `DB_*` - Database connection
- `LOG_*` - Logging configuration
- `MENU_SERVICE_URL` - Inter-service discovery (order-service → menu-service)
- `FEATURE_*` - Feature flags

### Menu Service (.env)

```
# Application
APP_ENV=development
SERVICE_NAME=menu-service
SERVICE_PORT=8080

# Database
DB_HOST=postgres
DB_PORT=5432
DB_NAME=classybites_db
DB_USER=classybites_app
DB_PASSWORD=<SECRET>

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Optional (future)
ENABLE_CACHE=false
CACHE_TTL_SECONDS=300
```

### Order Service (.env)

```
# Application
APP_ENV=development
SERVICE_NAME=order-service
SERVICE_PORT=8080

# Database
DB_HOST=postgres
DB_PORT=5432
DB_NAME=classybites_db
DB_USER=classybites_app
DB_PASSWORD=<SECRET>

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Service Discovery
MENU_SERVICE_URL=http://menu-service:8080
MENU_SERVICE_TIMEOUT_SECONDS=5

# Feature Flags
ENABLE_RECOMMENDATIONS=false
```

### Frontend (.env)

```
# API Gateway
REACT_APP_API_BASE_URL=http://gateway:8080
REACT_APP_API_TIMEOUT_MS=5000

# Feature Flags
REACT_APP_ENABLE_DARK_MODE=false
REACT_APP_ENABLE_RECOMMENDATIONS=false
```

### PostgreSQL (Kubernetes Secret)

```
DB_USER=classybites_app
DB_PASSWORD=<SECRET>
DB_ROOT_PASSWORD=<SECRET>
```

### Configuration Strategy

**ConfigMap Usage (Kubernetes):**
- Non-sensitive, environment-specific settings
- Deployed separately for dev/prod via values files
- Easy to update without rebuilding images

**Secret Usage (Kubernetes):**
- Database credentials
- JWT secrets (when added)
- API keys (when added)
- Stored as base64-encoded in etcd
- Can be integrated with AWS Secrets Manager (Phase 8)

**Validation:**
Each application must validate at startup:
1. All required environment variables are set
2. Database connection is established
3. Service dependencies are reachable (with timeouts)
4. Fail fast with clear error messages

---

## 5. SERVICE COMMUNICATION DESIGN

### 5.1 Synchronous Communication (HTTP)

```
┌─────────────────┐
│    Frontend     │
│    (React)      │
└────────┬────────┘
         │
         │ HTTP/REST
         │
┌────────▼──────────┐
│  API Gateway      │
│   (NGINX)         │
└────┬───────────┬──┘
     │           │
     │ HTTP      │ HTTP
     │           │
  ┌──▼──┐    ┌──▼──────────┐
  │Menu │    │   Order     │
  │ Srv │    │   Service   │
  └──┬──┘    └──┬───────┬──┘
     │          │       │
     │ HTTP     │       │ Calls during:
     │ Call     │       │ - Validate items
     │          │       │ - Calculate prices
     │          │       │
  ┌──▼──────────▼──┐    │
  │ PostgreSQL     │◄───┘
  │ (shared db)    │
  └────────────────┘
```

### 5.2 Service-to-Service Communication

When order-service needs to validate a menu item:

```
order-service calls:
GET http://menu-service:8080/menu/{item_id}

Headers: Content-Type: application/json

Response:
{
  "id": 1,
  "name": "Grilled Salmon",
  "price": 24.99,
  "available": true
}

Error handling:
- If menu-service is unavailable → retry with exponential backoff
- Timeout after 5 seconds (MENU_SERVICE_TIMEOUT_SECONDS)
- Return 503 Service Unavailable to client
```

### 5.3 Data Consistency Strategy (Version 1)

**Approach: Synchronous with Price Snapshot**

When order is created:
1. order-service calls menu-service to get current prices
2. Stores `price_at_order` in `order_items` table (immutable)
3. If menu-service is unreachable → operation fails

**Why?** 
- Ensures consistency in Version 1 (simple, no saga pattern needed)
- Prices are captured at order time (audit trail)
- Can be upgraded to async in Version 2+ if needed

### 5.4 Circuit Breaker Pattern (Future - Version 2+)

For resilience when calling menu-service:
- Track failure count
- If failures exceed threshold → open circuit
- Return cached/default response or fail gracefully
- Half-open state for recovery testing

---

## 6. LOGGING STRATEGY

### 6.1 Structured Logging (JSON Format)

Every service must log in JSON format for:
- Easy parsing by log aggregation tools (ELK, Datadog, CloudWatch)
- Structured fields for filtering/searching
- Correlation across services

### 6.2 Log Levels

```
DEBUG   - Development/troubleshooting
INFO    - Normal operations, important events
WARN    - Recoverable issues
ERROR   - Service/business logic errors
CRITICAL - System failures, data loss risk
```

### 6.3 Standard Log Fields

Every log entry must include:

```json
{
  "timestamp": "2026-02-23T10:30:45.123Z",
  "service_name": "menu-service",
  "app_env": "production",
  "log_level": "INFO",
  "trace_id": "abc-123-def-456",
  "span_id": "xyz-789",
  "message": "Order created successfully",
  "request_id": "req-001",
  "user_id": null,
  "http_method": "POST",
  "http_path": "/orders",
  "http_status": 201,
  "duration_ms": 245,
  "service_dependencies": {
    "menu_service": "healthy",
    "database": "healthy"
  },
  "error": null,
  "custom_fields": {
    "order_id": "ORD-001",
    "item_count": 3,
    "total_price": 45.99
  }
}
```

### 6.4 Middleware Logging

Each FastAPI service logs:
- **Request:** method, path, headers, body (sanitized)
- **Response:** status code, latency, response size
- **Errors:** exception type, stack trace, context

### 6.5 Database Operation Logging

```json
{
  "timestamp": "2026-02-23T10:30:45.123Z",
  "service_name": "order-service",
  "message": "Database query executed",
  "operation": "INSERT",
  "table": "orders",
  "query_time_ms": 12,
  "rows_affected": 1
}
```

### 6.6 inter-Service Communication Logging

When order-service calls menu-service:

```json
{
  "timestamp": "2026-02-23T10:30:45.123Z",
  "service_name": "order-service",
  "message": "External service call",
  "target_service": "menu-service",
  "http_method": "GET",
  "http_path": "/menu/1",
  "http_status": 200,
  "latency_ms": 45,
  "trace_id": "abc-123-def-456"
}
```

### 6.7 Log Destinations

**Development:**
- Console output (pretty-printed or JSON)
- File: `logs/app.log`

**Production:**
- Stdout/Stderr only (Kubernetes/Docker captures)
- Collect via ELK, CloudWatch, or similar
- Retention: 30 days (configurable)

### 6.8 Sensitive Data Masking

Never log:
- Database passwords
- JWT tokens
- Credit card numbers
- Personal identity info

Example sanitization:
```json
{
  "message": "Database connection established",
  "db_host": "postgres.db.internal",
  "db_user": "classybites_app",
  "db_password": "***REDACTED***"
}
```

---

## SUMMARY: Design Phase Complete ✓

The design above covers:

✅ **Project Structure** - Clear folder hierarchy for scalable development  
✅ **API Design** - RESTful endpoints with versioning strategy  
✅ **Database Schema** - Normalized, indexed, ready for growth  
✅ **Environment Variables** - 12-factor compliant configuration  
✅ **Service Communication** - Synchronous HTTP with fallback strategy  
✅ **Logging Strategy** - Structured JSON, trace IDs, sensitive data handling  

---

## NEXT STEPS

When ready, proceed to **Phase 2 - Dockerization**:
- Dockerfile for each service (multi-stage, non-root)
- .dockerignore files
- docker-compose.yml for local development

Confirm when you're ready to proceed! 🚀
