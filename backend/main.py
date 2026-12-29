
import os
import time
import sqlite3
import logging
from rate_limiter import check_rate_limit
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from database import initialize_database
from schema import get_database_schema
from ai_engine import generate_sql
from sql_guard import execute_safe_query, SQLSecurityError


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sqlpilot")


@asynccontextmanager
async def lifespan(app: FastAPI):

    initialize_database()

    print("=" * 60)
    print("SQLPILOT AI - BACKEND STARTED")
    print("=" * 60)

    yield


app = FastAPI(
    title="SQLPilot AI",
    description=(
        "Safe Natural Language to SQL "
        "Business Analytics Assistant"
    ),
    version="1.0.0",
    lifespan=lifespan
)


# CORS configuration
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

frontend_url = os.getenv("FRONTEND_URL")

if frontend_url:
    allowed_origins.append(
        frontend_url.rstrip("/")
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


class QueryRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=1000
    )


@app.get("/")
def root():

    return {
        "application": "SQLPilot AI",
        "version": "1.0.0",
        "status": "Running",
        "documentation": "/docs"
    }


@app.get("/api/health")
def health_check():

    try:

        result = execute_safe_query(
            "SELECT COUNT(*) FROM customers"
        )

        return {
            "status": "healthy",
            "database": "connected",
            "customers": result["rows"][0][0],
            "ai_configured": bool(
                os.getenv("GEMINI_API_KEY")
            ),
            "model": os.getenv("GEMINI_MODEL"),
            "security_engine": "active"
        }

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Backend health check failed."
        )


@app.get("/api/schema")
def database_schema():

    return {
        "database": "SQLite",
        "schema": get_database_schema(),
        "table_count": 5
    }


def get_scalar(sql):

    result = execute_safe_query(sql)

    return result["rows"][0][0]


@app.get("/api/dashboard")
def dashboard():

    try:

        customers = get_scalar(
            "SELECT COUNT(*) FROM customers"
        )

        products = get_scalar(
            "SELECT COUNT(*) FROM products"
        )

        orders = get_scalar(
            "SELECT COUNT(*) FROM orders"
        )

        completed_orders = get_scalar("""
            SELECT COUNT(*)
            FROM orders
            WHERE status = 'Completed'
        """)

        revenue = get_scalar("""
            SELECT COALESCE(SUM(amount), 0)
            FROM payments
            WHERE payment_status = 'Success'
        """)

        average_order_value = get_scalar("""
            SELECT COALESCE(AVG(amount), 0)
            FROM payments
            WHERE payment_status = 'Success'
        """)

        monthly_sales = execute_safe_query("""
            SELECT
                strftime('%Y-%m', payment_date)
                    AS month,
                ROUND(SUM(amount), 2) AS revenue
            FROM payments
            WHERE payment_status = 'Success'
            GROUP BY month
            ORDER BY month
        """)

        category_sales = execute_safe_query("""
            SELECT
                p.category,
                ROUND(SUM(oi.subtotal), 2)
                    AS revenue
            FROM order_items oi
            JOIN products p
                ON oi.product_id = p.product_id
            JOIN orders o
                ON oi.order_id = o.order_id
            WHERE o.status = 'Completed'
            GROUP BY p.category
            ORDER BY revenue DESC
        """)

        order_status = execute_safe_query("""
            SELECT status, COUNT(*) AS count
            FROM orders
            GROUP BY status
        """)

        return {
            "customers": customers,
            "products": products,
            "orders": orders,
            "completed_orders": completed_orders,
            "total_revenue": round(revenue, 2),
            "average_order_value": round(
                average_order_value, 2
            ),
            "currency": "INR",
            "monthly_sales": [
                {
                    "month": row[0],
                    "revenue": row[1]
                }
                for row in monthly_sales["rows"]
            ],
            "category_sales": [
                {
                    "category": row[0],
                    "revenue": row[1]
                }
                for row in category_sales["rows"]
            ],
            "order_status": [
                {
                    "status": row[0],
                    "count": row[1]
                }
                for row in order_status["rows"]
            ]
        }

    except Exception as error:

        logger.error(
            "Dashboard error: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to load dashboard."
        )


@app.get("/api/examples")
def example_questions():

    return {
        "questions": [
            "What is the total revenue?",
            "Show the top 5 products by sales.",
            "How many customers are registered?",
            "Show monthly revenue for 2026.",
            "Which city has the most customers?",
            "Show revenue by product category.",
            "What is the average order value?",
            "Show the number of completed orders.",
            "Which payment method is most popular?",
            "Show the top 10 customers by spending.",
            "Which products have the lowest stock?",
            "Compare sales in 2025 and 2026."
        ]
    }


@app.post(
    "/api/query",
    dependencies=[Depends(check_rate_limit)]
)
def process_query(request: QueryRequest):

    question = request.question.strip()

    if len(question) < 3:

        raise HTTPException(
            status_code=400,
            detail="Please enter a valid question."
        )

    start_time = time.monotonic()

    previous_error = None
    max_attempts = 2

    for attempt in range(1, max_attempts + 1):

        # Generate SQL using Gemini
        try:

            ai_result = generate_sql(
                question,
                previous_error=previous_error
            )

        except ValueError:

            raise HTTPException(
                status_code=400,
                detail=(
                    "The AI could not generate a "
                    "valid analytics query."
                )
            )

        except Exception as error:

            logger.error(
                "AI provider error: %s",
                type(error).__name__
            )

            raise HTTPException(
                status_code=503,
                detail=(
                    "AI service is temporarily unavailable. "
                    "Please try again later."
                )
            )

        # Validate and execute SQL
        try:

            result = execute_safe_query(
                ai_result["sql"]
            )

            chart_type = ai_result.get(
                "chart_type", "table"
            )

            if chart_type not in (
                "bar", "line", "pie", "table"
            ):
                chart_type = "table"

            return {
                "success": True,
                "question": question,
                "sql": result["sql"],
                "explanation": ai_result.get(
                    "explanation",
                    "Query executed successfully."
                ),
                "chart_type": chart_type,
                "columns": result["columns"],
                "rows": result["rows"],
                "row_count": result["row_count"],
                "truncated": result["truncated"],
                "security_status": result[
                    "security_status"
                ],
                "execution_time_ms": result[
                    "execution_time_ms"
                ],
                "total_time_ms": round(
                    (time.monotonic() - start_time)
                    * 1000,
                    2
                ),
                "attempts": attempt,
                "auto_corrected": attempt > 1
            }

        except SQLSecurityError:

            # Never retry a security violation
            raise HTTPException(
                status_code=400,
                detail=(
                    "Query blocked by SQLPilot "
                    "security policy. Only safe "
                    "read-only queries are allowed."
                )
            )

        except sqlite3.OperationalError as error:

            # Retry ordinary SQL execution errors
            previous_error = str(error)[:300]

            if attempt == max_attempts:

                raise HTTPException(
                    status_code=422,
                    detail=(
                        "Unable to generate a working "
                        "SQL query. Please rephrase "
                        "your question."
                    )
                )

        except Exception as error:

            logger.error(
                "Query error: %s",
                type(error).__name__
            )

            raise HTTPException(
                status_code=500,
                detail="Unable to process the query."
            )


if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000"))
    )
