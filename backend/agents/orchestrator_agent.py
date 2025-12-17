from typing import Dict, List
import logging
from .prediction_agent import PredictionAgent
from .security_agent import SecurityAgent
from .booking_agent import BookingAgent
from .customer_profile_agent import CustomerProfileAgent
from .voice_agent import VoiceAgent
from .rca_agent import RCAAgent

logger = logging.getLogger(__name__)

class OrchestratorAgent:
    """
    Master orchestration agent that coordinates all other agents
    """
    
    def __init__(self, db_session=None):
        self.prediction_agent = PredictionAgent()
        self.security_agent = SecurityAgent(db_session)
        self.booking_agent = BookingAgent(db_session)
        self.customer_profile_agent = CustomerProfileAgent(db_session)
        self.voice_agent = VoiceAgent()
        self.rca_agent = RCAAgent()
        self.db_session = db_session
    
    async def orchestrate(self, telemetry_data: Dict, customer_id: str) -> Dict:
        """
        Main orchestration flow
        
        Flow:
        1. Security validation
        2. Prediction
        3. Customer profile retrieval
        4. Service slot booking (if high risk)
        5. Voice notification (if high risk)
        6. RCA analysis
        
        Args:
            telemetry_data: Vehicle telemetry data
            customer_id: Customer identifier
        
        Returns:
            Consolidated response with all agent outputs
        """
        logger.info(f"Starting orchestration for customer {customer_id}")
        
        response = {
            "customer_id": customer_id,
            "vehicle_id": telemetry_data.get('vehicle_id'),
            "timestamp": telemetry_data.get('timestamp'),
            "workflow_steps": []
        }
        
        try:
            # Step 1: Security validation
            logger.info("Step 1: Security validation")
            security_result = await self.security_agent.check(
                telemetry_data, 
                {"customer_id": customer_id}
            )
            response["workflow_steps"].append({"step": "security", "status": "completed"})
            
            if not security_result["approved"]:
                response["status"] = "blocked"
                response["reason"] = security_result["reason"]
                logger.warning(f"Request blocked: {security_result['reason']}")
                return response
            
            # Step 2: Prediction
            logger.info("Step 2: Running prediction")
            prediction = await self.prediction_agent.predict(telemetry_data)
            response["prediction"] = prediction
            response["workflow_steps"].append({"step": "prediction", "status": "completed"})
            
            # Step 3: Get customer profile
            logger.info("Step 3: Retrieving customer profile")
            customer_profile = await self.customer_profile_agent.get_profile(customer_id)
            response["customer_profile"] = customer_profile
            response["workflow_steps"].append({"step": "customer_profile", "status": "completed"})
            
            # Step 4: Booking (if risk is high or critical)
            risk_level = prediction["risk_level"]
            if risk_level in ["high", "critical"]:
                logger.info(f"Step 4: Booking service (risk level: {risk_level})")
                
                booking_result = await self.booking_agent.select_slot(
                    customer_id=customer_id,
                    vehicle_id=telemetry_data.get('vehicle_id'),
                    predicted_component=prediction["predicted_component"],
                    risk_level=risk_level,
                    preferences=customer_profile.get("preferences", {})
                )
                response["booking"] = booking_result
                response["workflow_steps"].append({"step": "booking", "status": "completed"})
                
                # Step 5: Voice notification
                logger.info("Step 5: Preparing voice notification")
                voice_result = await self.voice_agent.generate_call_script(
                    customer_name=customer_profile.get("name", "Customer"),
                    vehicle_id=telemetry_data.get('vehicle_id'),
                    issue=prediction["predicted_component"],
                    risk_level=risk_level,
                    booking_details=booking_result.get("slot_details"),
                    language=customer_profile.get("language", "en")
                )
                response["voice_notification"] = voice_result
                response["workflow_steps"].append({"step": "voice_notification", "status": "completed"})
            else:
                response["booking"] = {"status": "not_required", "reason": f"Risk level {risk_level} does not require immediate booking"}
            
            # Step 6: RCA Analysis
            logger.info("Step 6: RCA analysis")
            rca_result = await self.rca_agent.analyze(
                component=prediction["predicted_component"],
                symptoms={
                    "risk_score": prediction["risk_score"],
                    "features": prediction.get("features", {}),
                    "telemetry": telemetry_data
                }
            )
            response["rca_analysis"] = rca_result
            response["workflow_steps"].append({"step": "rca", "status": "completed"})
            
            response["status"] = "success"
            response["message"] = "Orchestration completed successfully"
            
            logger.info(f"Orchestration completed for customer {customer_id}")
            return response
            
        except Exception as e:
            logger.error(f"Orchestration failed: {str(e)}")
            response["status"] = "error"
            response["error"] = str(e)
            return response
