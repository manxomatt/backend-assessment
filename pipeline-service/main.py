"""
FastAPI Pipeline Service
Provides data ingestion from Flask mock server and customer API endpoints.
"""

from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db, init_db
from models.customer import Customer
from services.ingestion import IngestionService

app = FastAPI(
    title="Customer Pipeline Service",
    description="Data ingestion and customer API service",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    init_db()


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "pipeline-service"
    }


@app.post("/api/ingest")
async def ingest_data(db: Session = Depends(get_db)):
    """
    Trigger data ingestion from Flask mock server.
    
    Fetches all customer data with auto-pagination and upserts into PostgreSQL.
    
    Returns:
        JSON response with ingestion status and record count
    """
    try:
        service = IngestionService(db)
        result = await service.ingest()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/customers")
async def get_customers(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Records per page"),
    db: Session = Depends(get_db)
):
    """
    Get paginated list of customers from database.
    
    Args:
        page: Page number (default: 1)
        limit: Number of records per page (default: 10, max: 100)
    
    Returns:
        JSON response with paginated customer data
    """
    # Calculate offset
    offset = (page - 1) * limit
    
    # Get total count
    total = db.query(func.count(Customer.customer_id)).scalar()
    
    # Get paginated customers
    customers = db.query(Customer).offset(offset).limit(limit).all()
    
    return {
        "data": [customer.to_dict() for customer in customers],
        "total": total,
        "page": page,
        "limit": limit
    }


@app.get("/api/customers/{customer_id}")
async def get_customer(customer_id: str, db: Session = Depends(get_db)):
    """
    Get a single customer by ID from database.
    
    Args:
        customer_id: The customer ID to retrieve
    
    Returns:
        JSON response with customer data or 404 error
    """
    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id
    ).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customer.to_dict()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
