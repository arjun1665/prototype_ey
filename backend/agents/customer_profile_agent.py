from typing import Dict, Optional
import logging
from ..db.models import Customer

logger = logging.getLogger(__name__)

class CustomerProfileAgent:
    """
    Agent responsible for customer profile and preferences
    """
    
    def __init__(self, db_session=None):
        self.db_session = db_session
        # Mock customer data for demo
        self.mock_customers = {
            "CUST-001": {
                "customer_id": "CUST-001",
                "name": "John Smith",
                "email": "john.smith@example.com",
                "phone": "+1-555-0101",
                "language": "en",
                "preferred_channel": "email",
                "preferences": {
                    "time_window_start": "09:00",
                    "time_window_end": "17:00",
                    "preferred_location": "downtown",
                    "max_distance_km": 20
                }
            },
            "CUST-002": {
                "customer_id": "CUST-002",
                "name": "Maria Garcia",
                "email": "maria.garcia@example.com",
                "phone": "+1-555-0102",
                "language": "es",
                "preferred_channel": "sms",
                "preferences": {
                    "time_window_start": "10:00",
                    "time_window_end": "18:00",
                    "preferred_location": "northside",
                    "max_distance_km": 15
                }
            }
        }
    
    async def get_profile(self, customer_id: str) -> Dict:
        """
        Get customer profile and preferences
        
        Args:
            customer_id: Customer identifier
        
        Returns:
            Dict with customer profile
        """
        try:
            # In production, query from database
            # customer = await self.db_session.query(Customer).filter(
            #     Customer.customer_id == customer_id
            # ).first()
            
            # For demo, use mock data
            if customer_id in self.mock_customers:
                profile = self.mock_customers[customer_id]
            else:
                # Default profile for unknown customers
                profile = {
                    "customer_id": customer_id,
                    "name": "Valued Customer",
                    "email": f"{customer_id}@example.com",
                    "phone": "+1-555-0000",
                    "language": "en",
                    "preferred_channel": "email",
                    "preferences": {
                        "time_window_start": "09:00",
                        "time_window_end": "17:00",
                        "max_distance_km": 25
                    }
                }
            
            logger.info(f"Retrieved profile for customer {customer_id}")
            return profile
            
        except Exception as e:
            logger.error(f"Failed to get customer profile: {str(e)}")
            raise
    
    async def update_preferences(self, customer_id: str, preferences: Dict) -> Dict:
        """
        Update customer preferences
        
        Args:
            customer_id: Customer identifier
            preferences: New preferences to update
        
        Returns:
            Updated profile
        """
        try:
            # In production, update database
            if customer_id in self.mock_customers:
                self.mock_customers[customer_id]['preferences'].update(preferences)
            
            logger.info(f"Updated preferences for customer {customer_id}")
            return await self.get_profile(customer_id)
            
        except Exception as e:
            logger.error(f"Failed to update preferences: {str(e)}")
            raise
    
    async def create_profile(self, customer_data: Dict) -> Dict:
        """
        Create new customer profile
        
        Args:
            customer_data: Customer information
        
        Returns:
            Created profile
        """
        try:
            customer_id = customer_data.get('customer_id')
            
            # In production, save to database
            # customer = Customer(**customer_data)
            # self.db_session.add(customer)
            # await self.db_session.commit()
            
            # For demo, add to mock data
            self.mock_customers[customer_id] = customer_data
            
            logger.info(f"Created profile for customer {customer_id}")
            return customer_data
            
        except Exception as e:
            logger.error(f"Failed to create profile: {str(e)}")
            raise
