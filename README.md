# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.

# SQLPilot AI

### AI-Powered Natural Language to SQL Business Analytics Platform

SQLPilot AI is a full-stack business intelligence application
that allows users to interact with a relational database using
natural language instead of writing complex SQL queries.

The platform combines Generative AI, secure SQL execution,
interactive data visualization, and REST APIs to make business
analytics more accessible.

## Key Features

- Natural language to SQL conversion using Google Gemini
- Interactive business analytics dashboard
- Automatic database schema extraction
- Multi-layer SQL security validation
- Read-only database execution
- Automatic SQL error correction
- Dynamic charts and tabular results
- Query execution time monitoring
- Query history and suggested questions
- Sensitive column access restrictions
- API rate limiting and concurrency protection
- 36 passing automated unit tests

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| Generative AI | Google Gemini 3.5 Flash-Lite |
| Database | SQLite |
| SQL Parsing | SQLGlot |
| Visualization | Recharts |
| HTTP Client | Axios |
| Synthetic Data | Faker |
| Testing | Pytest |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[React Analytics Dashboard]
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

1. The user enters a business question in natural language.
2. FastAPI receives and validates the request.
3. The rate limiter checks API usage.
4. The AI engine provides database schema context to Gemini.
5. Gemini generates a SQL query and explanation.
6. The SQL security engine validates the generated query.
7. Approved queries execute against the read-only database.
8. Results are returned to the React dashboard.
9. The frontend displays tables, charts and query metrics.

## Database Design

The application uses a synthetic e-commerce database.

| Table | Purpose |
|---|---|
| customers | Customer information |
| products | Product and inventory details |
| orders | Customer order information |
| order_items | Individual products within orders |
| payments | Payment and revenue information |

The demonstration dataset contains:

- 500 customers
- 100 products
- 3,000 orders
- Five interconnected relational tables

All data is synthetic and generated for demonstration purposes.

## Security Architecture

SQLPilot AI does not directly trust AI-generated SQL.

The application implements:

- SELECT-only query enforcement
- SQL syntax tree validation using SQLGlot
- Allowed database table validation
- Sensitive column restrictions
- SQLite authorization controls
- Read-only database connections
- Multiple SQL statement prevention
- Query execution timeout
- Maximum result limit of 100 rows
- Restricted SQL functions
- Server-side API key management

### API Usage Protection

- Maximum 5 query requests per minute per client IP
- Global daily limit of 50 query requests
- Maximum 2 concurrent AI requests
- HTTP 429 responses for excessive usage

These limits use in-memory counters and are intended for
a single-process demonstration deployment. Counters reset
when the backend restarts.

## Example Business Questions

- What is the total revenue?
- How many customers are registered?
- Show the top five products by sales.
- Which city has the most customers?
- Show monthly revenue for 2026.
- Which payment method is most popular?
- Compare sales in 2025 and 2026.
- Show revenue by product category.

## REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /api/health | Backend health check |
| GET | /api/dashboard | Business analytics metrics |
| GET | /api/schema | Database schema |
| GET | /api/examples | Suggested questions |
| POST | /api/query | Natural language query execution |
| GET | /docs | Interactive API documentation |

## Project Structure

```text
SQLPilot-AI/
├── backend/
│   ├── ai_engine.py
│   ├── database.py
│   ├── main.py
│   ├── rate_limiter.py
│   ├── schema.py
│   ├── sql_guard.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── .env.example
├── tests/
│   ├── test_rate_limiter.py
│   └── test_sql_guard.py
├── .env.example
├── .gitignore
└── README.md
```

## Local Installation

### Prerequisites

- Python 3.13
- Compatible Node.js version
- npm
- Git
- Google Gemini API key

### Backend Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

Create a `.env` file in the project root using
`.env.example` as a template.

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

Backend URL: http://localhost:8000

API documentation: http://localhost:8000/docs

### Frontend Setup

Open a separate terminal.

```powershell
cd frontend
npm ci
npm run dev
```

Frontend URL: http://localhost:5173

## Automated Testing

Run the test suite from the project root:

```powershell
python -m pytest tests -v
```

### Verified Local Test Results

| Test Category | Passed |
|---|---:|
| SQL Security | 29 |
| API Rate Limiting | 7 |
| Total | 36 |

All 36 automated unit tests passed during local validation.

The frontend also passed ESLint validation and
production build verification.

## Deployment

Planned deployment architecture:

- Frontend: Vercel
- Backend: Render
- Source Code: GitHub
- Database: SQLite

Live application links will be added after deployment.

## Limitations

- AI-generated SQL may require correction.
- The application uses a synthetic demonstration dataset.
- Gemini API usage is subject to provider quotas.
- In-memory rate limits reset after server restarts.
- The application is designed as a portfolio demonstration,
  not a production enterprise analytics system.

## Future Enhancements

- PostgreSQL integration
- User authentication and role-based access control
- Persistent distributed rate limiting
- Custom dataset uploads
- Export analytics reports
- Multi-database support
- Advanced query caching

## Developer

**Akash K**

Integrated M.Tech in Software Engineering  
VIT, Vellore

Interests: Generative AI, Machine Learning,
Full-Stack Development and Data Engineering.

## Disclaimer

This project was developed for educational,
technical demonstration and portfolio purposes.
