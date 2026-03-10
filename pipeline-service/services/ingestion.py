"""
Ingestion service for fetching data from Flask mock server
and upserting into PostgreSQL database.
"""

import os
from datetime import datetime
from typing import List, Dict, Any

import httpx
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from models.customer import Customer


class IngestionService:
    """Service for ingesting customer data from Flask mock server."""
    
    def __init__(self, db: Session):
        """
        Initialize the ingestion service.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self.mock_server_url = os.getenv(
            "MOCK_SERVER_URL",
            "http://mock-server:5000"
        )
    
    async def fetch_all_customers(self) -> List[Dict[str, Any]]:
        """
        Fetch all customers from the Flask mock server with auto-pagination.
        
        Returns:
            List of all customer records
        """
        all_customers = []
        page = 1
        limit = 10
        
        async with httpx.AsyncClient() as client:
            while True:
                response = await client.get(
                    f"{self.mock_server_url}/api/customers",
                    params={"page": page, "limit": limit}
                )
                response.raise_for_status()
                data = response.json()
                
                customers = data.get("data", [])
                all_customers.extend(customers)
                
                total = data.get("total", 0)
                
                # Check if we've fetched all records
                if len(all_customers) >= total or not customers:
                    break
                
                page += 1
        
        return all_customers
    
    def upsert_customers(self, customers: List[Dict[str, Any]]) -> int:
        """
        Upsert customer records into the database.
        Uses PostgreSQL's ON CONFLICT DO UPDATE for upsert logic.
        
        Args:
            customers: List of customer dictionaries
            
        Returns:
            Number of records processed
        """
        if not customers:
            return 0
        
        for customer_data in customers:
            # Parse date fields
            date_of_birth = None
            if customer_data.get("date_of_birth"):
                date_of_birth = datetime.strptime(
                    customer_data["date_of_birth"], "%Y-%m-%d"
                ).date()
            
            created_at = None
            if customer_data.get("created_at"):
                created_at = datetime.fromisoformat(
                    customer_data["created_at"].replace("Z", "+00:00")
                )
            
            # Prepare the insert statement with upsert
            stmt = insert(Customer).values(
                customer_id=customer_data["customer_id"],
                first_name=customer_data["first_name"],
                last_name=customer_data["last_name"],
                email=customer_data["email"],
                phone=customer_data.get("phone"),
                address=customer_data.get("address"),
                date_of_birth=date_of_birth,
                account_balance=customer_data.get("account_balance"),
                created_at=created_at
            )
            
            # On conflict, update all fields except customer_id
            stmt = stmt.on_conflict_do_update(
                index_elements=["customer_id"],
                set_={
                    "first_name": stmt.excluded.first_name,
                    "last_name": stmt.excluded.last_name,
                    "email": stmt.excluded.email,
                    "phone": stmt.excluded.phone,
                    "address": stmt.excluded.address,
                    "date_of_birth": stmt.excluded.date_of_birth,
                    "account_balance": stmt.excluded.account_balance,
                    "created_at": stmt.excluded.created_at
                }
            )
            
            self.db.execute(stmt)
        
        self.db.commit()
        return len(customers)
    
    async def ingest(self) -> Dict[str, Any]:
        """
        Main ingestion method that fetches and upserts all customer data.
        
        Returns:
            Dictionary with ingestion status and record count
        """
        # Fetch all customers from mock server
        customers = await self.fetch_all_customers()
        
        # Upsert into database
        records_processed = self.upsert_customers(customers)
        
        return {
            "status": "success",
            "records_processed": records_processed
        }
