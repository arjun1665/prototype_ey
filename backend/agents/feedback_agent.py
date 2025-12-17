from typing import Dict
import logging
from datetime import datetime, timezone
from ..db.models import Feedback, Booking

logger = logging.getLogger(__name__)

class FeedbackAgent:
    """
    Agent responsible for collecting and storing service feedback
    """
    
    def __init__(self, db_session=None):
        self.db_session = db_session
    
    async def submit_feedback(self, booking_id: str, feedback_data: Dict) -> Dict:
        """
        Submit service completion feedback
        
        Args:
            booking_id: Booking identifier
            feedback_data: Dict with:
                - csat_score: Customer satisfaction score (1-5)
                - technician_notes: Notes from technician
                - actual_issue: What was actually found
                - resolution_time: Time taken in hours
        
        Returns:
            Dict with confirmation
        """
        try:
            # Validate CSAT score
            csat_score = feedback_data.get('csat_score', 0)
            if not (1 <= csat_score <= 5):
                return {
                    "status": "error",
                    "error": "CSAT score must be between 1 and 5"
                }
            
            # In production, save to database
            # feedback = Feedback(
            #     booking_id=booking_id,
            #     csat_score=csat_score,
            #     technician_notes=feedback_data.get('technician_notes', ''),
            #     actual_issue=feedback_data.get('actual_issue', ''),
            #     resolution_time=feedback_data.get('resolution_time', 0.0)
            # )
            # self.db_session.add(feedback)
            # 
            # # Update booking status
            # booking = await self.db_session.query(Booking).filter(
            #     Booking.booking_id == booking_id
            # ).first()
            # booking.status = 'completed'
            # booking.completion_date = datetime.now(timezone.utc)
            # 
            # await self.db_session.commit()
            
            # Analyze feedback for retraining
            await self._analyze_feedback(booking_id, feedback_data)
            
            logger.info(f"Feedback submitted for booking {booking_id}: CSAT={csat_score}")
            
            return {
                "status": "success",
                "message": "Feedback recorded successfully",
                "booking_id": booking_id,
                "csat_score": csat_score,
                "stored_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to submit feedback: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def get_feedback(self, booking_id: str) -> Dict:
        """
        Get feedback for a specific booking
        
        Args:
            booking_id: Booking identifier
        
        Returns:
            Dict with feedback data
        """
        try:
            # In production, query from database
            # feedback = await self.db_session.query(Feedback).filter(
            #     Feedback.booking_id == booking_id
            # ).first()
            
            # Mock response for demo
            return {
                "status": "success",
                "booking_id": booking_id,
                "feedback": {
                    "csat_score": 4,
                    "technician_notes": "Replaced brake pads as predicted",
                    "actual_issue": "brake_system",
                    "resolution_time": 2.5
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get feedback: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def _analyze_feedback(self, booking_id: str, feedback_data: Dict):
        """
        Analyze feedback for model retraining
        
        This method would:
        1. Compare predicted vs actual issue
        2. Calculate prediction accuracy
        3. Store for periodic retraining
        4. Flag cases where prediction was incorrect
        """
        actual_issue = feedback_data.get('actual_issue', '')
        # In production, compare with original prediction
        # and store for retraining pipeline
        
        logger.info(f"Feedback analysis: actual_issue={actual_issue}")
    
    async def get_aggregate_metrics(self, time_period: str = "month") -> Dict:
        """
        Get aggregate feedback metrics
        
        Args:
            time_period: Time period for aggregation (day/week/month)
        
        Returns:
            Dict with aggregate metrics
        """
        try:
            # In production, query and aggregate from database
            # Mock metrics for demo
            return {
                "status": "success",
                "time_period": time_period,
                "metrics": {
                    "average_csat": 4.2,
                    "total_feedback": 156,
                    "prediction_accuracy": 0.87,
                    "average_resolution_time": 2.8,
                    "breakdown_by_component": {
                        "brake_system": {"count": 45, "accuracy": 0.91},
                        "cooling_system": {"count": 38, "accuracy": 0.89},
                        "fuel_system": {"count": 32, "accuracy": 0.84},
                        "engine": {"count": 25, "accuracy": 0.82},
                        "electrical_system": {"count": 16, "accuracy": 0.75}
                    }
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get aggregate metrics: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }
