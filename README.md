# SQLPilot AI

## AI-Powered Natural Language to SQL Business Analytics Platform

SQLPilot AI is a full-stack business intelligence application that allows users to query a relational database using natural language instead of writing SQL manually.

It combines Generative AI, secure SQL execution, REST APIs and interactive data visualization.

## Key Features

- Natural language to SQL conversion using Google Gemini
- Interactive business analytics dashboard
- Automatic database schema extraction
- Multi-layer SQL security validation
- Read-only database execution
- Automatic SQL error correction
- Dynamic charts and tabular results
- Query execution performance monitoring
- Query history and suggested questions
- Sensitive column access restrictions
- API rate limiting and concurrency protection
- 36 passing automated unit tests

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| Generative AI | Gemini 3.5 Flash-Lite |
| Database | SQLite |
| SQL Validation | SQLGlot |
| Visualization | Recharts |
| HTTP Client | Axios |
| Synthetic Data | Faker |
| Testing | Pytest |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[React Dashboard]
    B --> C[FastAPI Backend]
    C --> D[API Rate Limiter]
    D --> E[Gemini AI Engine]
    E --> F[SQL Security Engine]
    F --> G[SQLite Database]
    G --> H[Query Results]
    H --> C
    C --> B
```

## How It Works

1. The user enters a business question.
2. FastAPI receives and validates the request.
3. The rate limiter checks API usage.
4. Gemini receives the database schema and generates SQL.
5. The SQL security engine validates the generated query.
6. Approved SQL executes against the read-only database.
7. Results are returned to the frontend.
8. The dashboard displays results, charts and query metrics.

## Database Design

The project uses a synthetic e-commerce database containing:

- 500 customers
- 100 products
- 3,000 orders
- Five interconnected relational tables

| Table | Purpose |
|---|---|
| customers | Customer information |
| products | Product information |
| orders | Customer orders |
| order_items | Products within orders |
| payments | Payment and revenue information |

All data is synthetic and generated for demonstration purposes.

## Security Features

- SELECT-only SQL enforcement
- SQL abstract syntax tree validation
- Allowed table validation
- Sensitive column restrictions
- SQLite authorization controls
- Read-only database connections
- Multiple statement prevention
- Query execution timeout
- Maximum 100 result rows
- Restricted SQL functions
- Server-side API key protection

## API Usage Protection

- Five query requests per minute per client IP
- Global daily limit of 50 query requests
- Maximum two concurrent AI requests
- HTTP 429 response for excessive usage

Rate limits use in-memory counters and reset when the backend restarts.

## Example Business Questions

- What is the total revenue?
- How many customers are registered?
- Show the top five products by sales.
- Which city has the most customers?
- Show revenue by product category.
- Which payment method is most popular?

## REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Backend health check |
| GET | /api/dashboard | Business analytics |
| GET | /api/schema | Database schema |
| GET | /api/examples | Suggested questions |
| POST | /api/query | AI-powered SQL queries |
| GET | /docs | Interactive API documentation |

## Local Installation

### Backend

Requirements: Python 3.13, Git and a Gemini API key.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

Create a root .env file using .env.example as a template.

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
FRONTEND_URL=http://localhost:5173
PORT=8000
```

Start the backend:

```powershell
python backend/main.py
```

Backend: http://localhost:8000

API documentation: http://localhost:8000/docs

### Frontend

Install a compatible Node.js version and npm.

Open a separate terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Frontend: http://localhost:5173

## Automated Testing

```powershell
python -m pytest tests -v
```

| Test Category | Passed |
|---|---:|
| SQL Security | 29 |
| API Rate Limiting | 7 |
| Total | 36 |

All 36 automated unit tests passed during local validation.

Frontend ESLint validation and production build also passed.

## Deployment

Planned cloud deployment:

- Frontend: Vercel
- Backend: Render
- Source code: GitHub
- Database: SQLite

Live application links will be added after deployment.

## Limitations

- AI-generated SQL may require correction.
- The dataset is synthetic.
- Gemini API usage is subject to provider quotas.
- In-memory rate limits reset after server restarts.
- This application is a portfolio demonstration rather than an enterprise production system.

## Future Enhancements

- PostgreSQL integration
- User authentication
- Role-based access control
- Persistent rate limiting
- Custom dataset uploads
- Analytics report exports
- Multi-database support
- Query caching

## Developer

**Akash K**

Integrated M.Tech in Software Engineering

VIT, Vellore

Interests: Generative AI, Machine Learning, Full-Stack Development and Data Engineering.

## Disclaimer

This project was developed for educational and portfolio demonstration purposes.
