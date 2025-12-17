from typing import Dict, List
import logging
from datetime import datetime, timedelta, timezone
import uuid
from ..db.models import ServiceSlot, Booking

logger = logging.getLogger(__name__)

class BookingAgent:
    """
    Agent responsible for service slot booking
    """
    
    def __init__(self, db_session=None):
        self.db_session = db_session
    
    async def select_slot(self, customer_id: str, vehicle_id: str, 
                          predicted_component: str, risk_level: str,
                          preferences: Dict = None) -> Dict:
        """
        Select and book the best available service slot
        
        Args:
            customer_id: Customer identifier
            vehicle_id: Vehicle identifier
            predicted_component: Component that needs service
            risk_level: Risk level (low/medium/high/critical)
            preferences: Customer preferences (location, time window)
        
        Returns:
            Dict with booking details
        """
        try:
            # Get available slots (in production, query from database)
            available_slots = await self._get_available_slots()
            
            if not available_slots:
                return {
                    "status": "no_slots_available",
                    "message": "No service slots available at this time"
                }
            
            # Rank slots based on preferences and urgency
            ranked_slots = self._rank_slots(
                available_slots, 
                risk_level, 
                preferences or {}
            )
            
            # Select best slot
            best_slot = ranked_slots[0]
            
            # Create booking
            booking_id = str(uuid.uuid4())
            
            # In production, save to database
            # booking = Booking(
            #     booking_id=booking_id,
            #     customer_id=customer_id,
            #     vehicle_id=vehicle_id,
            #     slot_id=best_slot['id'],
            #     status='scheduled'
            # )
            # self.db_session.add(booking)
            # await self.db_session.commit()
            
            logger.info(f"Booking created: {booking_id} for customer {customer_id}")
            
            return {
                "status": "booked",
                "booking_id": booking_id,
                "slot_details": {
                    "service_center": best_slot['service_center'],
                    "date": best_slot['slot_date'],
                    "time": best_slot['slot_time'],
                    "distance_km": best_slot['distance_km'],
                    "estimated_duration": self._estimate_service_duration(predicted_component)
                },
                "component_to_service": predicted_component,
                "urgency": risk_level,
                "message": f"Service slot booked at {best_slot['service_center']} for {best_slot['slot_date']} {best_slot['slot_time']}"
            }
            
        except Exception as e:
            logger.error(f"Booking failed: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def _get_available_slots(self) -> List[Dict]:
        """
        Get available service slots (mock data for now)
        In production, query from database
        """
        # Mock available slots
        service_centers = [
            "Downtown Auto Service",
            "Northside Garage",
            "Express Car Care",
            "Premium Auto Works"
        ]
        
        slots = []
        base_date = datetime.now(timezone.utc)
        
        for i in range(10):
            slot_date = base_date + timedelta(days=i//4, hours=(i%4)*2)
            slots.append({
                "id": i + 1,
                "service_center": service_centers[i % len(service_centers)],
                "slot_date": slot_date.strftime("%Y-%m-%d"),
                "slot_time": slot_date.strftime("%H:%M"),
                "available": True,
                "distance_km": round(5 + (i * 2.5), 1),
                "load_factor": round(0.3 + (i * 0.05), 2)
            })
        
        return slots
    
    def _rank_slots(self, slots: List[Dict], risk_level: str, 
                    preferences: Dict) -> List[Dict]:
        """
        Rank service slots based on multiple factors
        
        Ranking criteria:
        - Urgency (risk level)
        - Distance
        - Load factor (how busy the center is)
        - Customer time preferences
        """
        urgency_weights = {
            "critical": {"time": 1.0, "distance": 0.3, "load": 0.2},
            "high": {"time": 0.8, "distance": 0.5, "load": 0.3},
            "medium": {"time": 0.5, "distance": 0.7, "load": 0.4},
            "low": {"time": 0.3, "distance": 0.8, "load": 0.5}
        }
        
        weights = urgency_weights.get(risk_level, urgency_weights["medium"])
        
        # Calculate scores
        for slot in slots:
            # Time score (earlier is better for high urgency)
            slot_datetime = datetime.strptime(f"{slot['slot_date']} {slot['slot_time']}", 
                                             "%Y-%m-%d %H:%M")
            days_from_now = (slot_datetime - datetime.now()).total_seconds() / 86400
            time_score = 1.0 / (1.0 + days_from_now)
            
            # Distance score (closer is better)
            distance_score = 1.0 / (1.0 + slot['distance_km'] / 10)
            
            # Load score (less busy is better)
            load_score = 1.0 - slot['load_factor']
            
            # Combined score
            slot['score'] = (
                weights['time'] * time_score +
                weights['distance'] * distance_score +
                weights['load'] * load_score
            )
        
        # Sort by score (descending)
        ranked = sorted(slots, key=lambda x: x['score'], reverse=True)
        return ranked
    
    def _estimate_service_duration(self, component: str) -> str:
        """
        Estimate service duration based on component
        """
        durations = {
            "brake_system": "2-3 hours",
            "cooling_system": "3-4 hours",
            "fuel_system": "2-4 hours",
            "engine": "4-6 hours",
            "electrical_system": "2-5 hours",
            "general": "2-3 hours"
        }
        return durations.get(component, "2-4 hours")
