# Ride Matching API

A simplified ride-hailing API built with FastAPI, similar to inDrive/Uber. Riders can request rides, and drivers can view and accept these rides.

## Features

- Rider ride request creation
- Driver view of available rides
- Driver ride acceptance with concurrency control
- Background notifications for riders
- JWT-based authentication with password hashing
- Input validation
- Async handling
- PostgreSQL database with SQLAlchemy ORM
- Automated API documentation with Swagger UI

## Setup and Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd fastapi-ride-matching
```



## Virtual Environment Setup

- python -m venv .venv
- source .venv/bin/activate
- .venv\\Scripts\\activate

## Install Dependencies

- pip install -r requirements.txt

## Running the Application

- uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

## Testing with Postman

- Register a user

- POST /auth/register

- JSON body: username, email, password, user_type

- Login to get tokens

- POST /auth/token

- Form-data: username and password

- Copy the access_token from the response

- Set Authorization header

- In Postman, choose Bearer Token and paste your access_token

- Rider creates a ride

- POST /rides/

- JSON body: pickup/dropoff coordinates + price

- Driver views available rides

- GET /rides/available

- Driver accepts a ride

- POST /rides/{ride_id}/accept


## Swagger UI

- Access interactive docs at http://127.0.0.1:8000/docs
