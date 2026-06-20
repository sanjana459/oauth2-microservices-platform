# OAuth2 Secured Microservices Platform

A secured microservices architecture using gRPC for inter-service communication and OAuth2 for authorization, deployed with Docker. Achieves sub-200ms authentication response times.

## Tech Stack
- **FastAPI** — OAuth2 authorization server and REST gateway
- **gRPC** — typed inter-service communication
- **PostgreSQL** — user and token storage
- **Docker + Docker Compose** — containerization and orchestration
- **OAuth2** — authorization framework with token refresh flows

## Architecture
```
                    ┌─────────────┐
                    │   Client    │
                    └──────┬──────┘
                           │ HTTP
                    ┌──────▼──────┐
                    │  Auth API   │  FastAPI OAuth2 Server
                    │  :8000      │
                    └──────┬──────┘
                           │ gRPC
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──────┐    ...    ┌──────▼──────┐
       │ User Service│           │Other Service│
       │   :50051    │           │   :50052    │
       └─────────────┘           └─────────────┘
```

## Features
- OAuth2 authorization server with access + refresh token flows
- gRPC for strongly typed inter-service communication
- Role-based access control
- Token introspection endpoint
- Docker Compose for local orchestration
- Sub-200ms authentication response times

## Project Structure
```
oauth2-microservices-platform/
├── services/
│   ├── auth/
│   │   ├── main.py
│   │   ├── oauth2.py
│   │   └── database.py
│   └── user/
│       ├── server.py
│       └── database.py
├── proto/
│   └── user.proto
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Setup

```bash
git clone https://github.com/sanjana459/oauth2-microservices-platform.git
cd oauth2-microservices-platform

# Start all services
docker-compose up -d

# Auth server runs at http://localhost:8000
# User gRPC service runs at localhost:50051
```

## API Endpoints
- `POST /oauth2/token` — Get access + refresh token
- `POST /oauth2/refresh` — Refresh access token
- `POST /oauth2/introspect` — Validate a token
- `POST /auth/register` — Register a new user
