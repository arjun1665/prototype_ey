from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime, timezone

# Import agents
from agents.prediction_agent import PredictionAgent
from agents.orchestrator_agent import OrchestratorAgent
from agents.security_agent import SecurityAgent
from agents.booking_agent import BookingAgent
from agents.customer_profile_agent import CustomerProfileAgent
from agents.voice_agent import VoiceAgent
from agents.rca_agent import RCAAgent
from agents.feedback_agent import FeedbackAgent

# Import database
from db.database import init_db, get_db

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Autonomous Predictive Maintenance System",
    description="Multi-agent predictive maintenance platform with ML models",
    version="1.0.0"
)

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for API
class TelemetryInput(BaseModel):
    vehicle_id: str
    speed: float
    engine_temperature: float
    fuel_efficiency: float
    ambient_temperature: float
    rpm: float
    brake_events: int
    anomaly_score: float = 0.0
    timestamp: Optional[str] = None

class OrchestrationInput(BaseModel):
    telemetry: TelemetryInput
    customer_id: str

class FeedbackInput(BaseModel):
    booking_id: str
    csat_score: int = Field(ge=1, le=5)
    technician_notes: str
    actual_issue: str
    resolution_time: float

class CustomerPreferencesUpdate(BaseModel):
    preferences: Dict

# Initialize agents (singleton pattern)
class AgentManager:
    _instance = None
    
    def __init__(self):
        self.prediction_agent = PredictionAgent()
        self.orchestrator_agent = None  # Will be initialized per request with db session
        self.security_agent = None
        self.booking_agent = None
        self.customer_profile_agent = None
        self.voice_agent = VoiceAgent()
        self.rca_agent = RCAAgent()
        self.feedback_agent = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

agent_manager = AgentManager.get_instance()

# API Endpoints

@api_router.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Autonomous Predictive Maintenance API",
        "version": "1.0.0",
        "status": "operational"
    }

@api_router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

# Agent 1: Prediction Agent
@api_router.post("/predict")
async def predict_failure(telemetry: TelemetryInput):
    """
    Predict vehicle failure from telemetry data
    
    Agent: Prediction Agent
    """
    try:
        telemetry_dict = telemetry.model_dump()
        result = await agent_manager.prediction_agent.predict(telemetry_dict)
        return {"status": "success", "prediction": result}
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Agent 2: Master Orchestration Agent
@api_router.post("/orchestrate")
async def orchestrate_workflow(input_data: OrchestrationInput):
    """
    Master orchestration workflow
    
    Agent: Orchestrator Agent (coordinates all other agents)
    """
    try:
        orchestrator = OrchestratorAgent()
        telemetry_dict = input_data.telemetry.model_dump()
        result = await orchestrator.orchestrate(telemetry_dict, input_data.customer_id)
        return {"status": "success", "result": result}
    except Exception as e:
        logger.error(f"Orchestration failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Agent 3: Security & Watchdog Agent
@api_router.post("/security/check")
async def security_check(telemetry: TelemetryInput, customer_id: str):
    """
    Validate telemetry and check for security threats
    
    Agent: Security Agent
    """
    try:
        security_agent = SecurityAgent()
        telemetry_dict = telemetry.model_dump()
        result = await security_agent.check(telemetry_dict, {"customer_id": customer_id})
        return {"status": "success", "security_check": result}
    except Exception as e:
        logger.error(f"Security check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Agent 4: Service Slot Booking Agent
@api_router.post("/booking/select")
async def select_service_slot(
    customer_id: str,
    vehicle_id: str,
    predicted_component: str,
    risk_level: str,
    preferences: Optional[Dict] = None
):
    """
    Select and book service slot
    
    Agent: Booking Agent
    """
    try:
        booking_agent = BookingAgent()
        result = await booking_agent.select_slot(
            customer_id=customer_id,
            vehicle_id=vehicle_id,
            predicted_component=predicted_component,
            risk_level=risk_level,
            preferences=preferences
        )
        return {"status": "success", "booking": result}
    except Exception as e:
        logger.error(f"Booking failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Agent 5: Customer Profile & Preference Agent
@api_router.get("/customer/{customer_id}/preferences")
async def get_customer_preferences(customer_id: str):
    """
    Get customer profile and preferences
    
    Agent: Customer Profile Agent
    """
    try:
        profile_agent = CustomerProfileAgent()
        result = await profile_agent.get_profile(customer_id)
        return {"status": "success", "profile": result}
    except Exception as e:
        logger.error(f"Failed to get preferences: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.put("/customer/{customer_id}/preferences")
async def update_customer_preferences(customer_id: str, update: CustomerPreferencesUpdate):
    """
    Update customer preferences
    
    Agent: Customer Profile Agent
    """
    try:
        profile_agent = CustomerProfileAgent()
        result = await profile_agent.update_preferences(customer_id, update.preferences)
        return {"status": "success", "profile": result}
    except Exception as e:
        logger.error(f"Failed to update preferences: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Agent 6: Voice Interaction Agent
@api_router.post("/voice/call")
async def generate_voice_call(
    customer_name: str,
    vehicle_id: str,
    issue: str,
    risk_level: str,
    booking_details: Dict,
    language: str = "en"
):
    """
    Generate voice call script
    
    Agent: Voice Agent
    """
    try:
        result = await agent_manager.voice_agent.generate_call_script(
            customer_name=customer_name,
            vehicle_id=vehicle_id,
            issue=issue,
            risk_level=risk_level,
            booking_details=booking_details,
            language=language
        )
        return {"status": "success", "voice_call": result}
    except Exception as e:
        logger.error(f"Voice call generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Agent 7: RCA & Manufacturing Insight Agent
@api_router.post("/rca/analyze")
async def analyze_root_cause(component: str, symptoms: Dict):
    """
    Analyze root cause using FAISS similarity search
    
    Agent: RCA Agent
    """
    try:
        result = await agent_manager.rca_agent.analyze(component, symptoms)
        return {"status": "success", "rca": result}
    except Exception as e:
        logger.error(f"RCA analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Agent 8: Feedback Agent
@api_router.post("/feedback")
async def submit_service_feedback(feedback: FeedbackInput):
    """
    Submit service completion feedback
    
    Agent: Feedback Agent
    """
    try:
        feedback_agent = FeedbackAgent()
        feedback_dict = feedback.model_dump()
        result = await feedback_agent.submit_feedback(feedback.booking_id, feedback_dict)
        return {"status": "success", "feedback": result}
    except Exception as e:
        logger.error(f"Feedback submission failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/feedback/{booking_id}")
async def get_feedback(booking_id: str):
    """
    Get feedback for a booking
    
    Agent: Feedback Agent
    """
    try:
        feedback_agent = FeedbackAgent()
        result = await feedback_agent.get_feedback(booking_id)
        return {"status": "success", "feedback": result}
    except Exception as e:
        logger.error(f"Failed to get feedback: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/feedback/metrics/aggregate")
async def get_aggregate_metrics(time_period: str = "month"):
    """
    Get aggregate feedback metrics
    
    Agent: Feedback Agent
    """
    try:
        feedback_agent = FeedbackAgent()
        result = await feedback_agent.get_aggregate_metrics(time_period)
        return {"status": "success", "metrics": result}
    except Exception as e:
        logger.error(f"Failed to get metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Include router in app
app.include_router(api_router)

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    await init_db()
    logger.info("Predictive Maintenance API started")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Predictive Maintenance API shutting down")
