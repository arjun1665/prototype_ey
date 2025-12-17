from typing import Dict
import logging
from datetime import datetime, timezone
from ..db.models import SecurityAudit

logger = logging.getLogger(__name__)

class SecurityAgent:
    """
    Security and watchdog agent for validating requests
    """
    
    def __init__(self, db_session=None):
        self.db_session = db_session
        self.max_telemetry_age_hours = 24
        self.suspicious_patterns = [
            "sql_injection",
            "xss_attempt",
            "invalid_vehicle_format"
        ]
    
    async def check(self, telemetry_data: Dict, metadata: Dict) -> Dict:
        """
        Validate telemetry data and detect suspicious patterns
        
        Args:
            telemetry_data: Telemetry data to validate
            metadata: Request metadata (customer_id, etc.)
        
        Returns:
            Dict with validation result:
                - approved: bool
                - risk_assessment: str
                - reason: str (if not approved)
        """
        risk_factors = []
        
        # 1. Check for required fields
        required_fields = ['vehicle_id', 'speed', 'engine_temperature', 'rpm']
        missing_fields = [f for f in required_fields if f not in telemetry_data]
        
        if missing_fields:
            return await self._log_security_event(
                event_type="blocked",
                request_data=telemetry_data,
                risk_assessment="high",
                action_taken="rejected",
                reason=f"Missing required fields: {missing_fields}"
            )
        
        # 2. Validate data ranges
        if not self._validate_ranges(telemetry_data):
            risk_factors.append("out_of_range_values")
        
        # 3. Check vehicle ID format
        vehicle_id = telemetry_data.get('vehicle_id', '')
        if not self._validate_vehicle_id(vehicle_id):
            risk_factors.append("invalid_vehicle_id")
        
        # 4. Check for SQL injection patterns (basic)
        if self._detect_sql_injection(str(telemetry_data)):
            return await self._log_security_event(
                event_type="blocked",
                request_data=telemetry_data,
                risk_assessment="critical",
                action_taken="blocked",
                reason="Potential SQL injection detected"
            )
        
        # 5. Rate limiting check (stub - would check Redis in production)
        # if not await self._check_rate_limit(metadata.get('customer_id')):
        #     risk_factors.append("rate_limit_exceeded")
        
        # Determine overall risk
        if len(risk_factors) == 0:
            risk_assessment = "low"
            approved = True
        elif len(risk_factors) <= 2:
            risk_assessment = "medium"
            approved = True
            logger.warning(f"Medium risk factors detected: {risk_factors}")
        else:
            risk_assessment = "high"
            approved = False
        
        # Log security event
        result = await self._log_security_event(
            event_type="approved" if approved else "blocked",
            request_data=telemetry_data,
            risk_assessment=risk_assessment,
            action_taken="approved" if approved else "blocked",
            reason=f"Risk factors: {risk_factors}" if not approved else "Validation passed"
        )
        
        return result
    
    def _validate_ranges(self, data: Dict) -> bool:
        """
        Validate that telemetry values are within expected ranges
        """
        ranges = {
            'speed': (0, 200),
            'engine_temperature': (0, 200),
            'fuel_efficiency': (0, 30),
            'ambient_temperature': (-20, 60),
            'rpm': (0, 10000),
            'brake_events': (0, 50)
        }
        
        for key, (min_val, max_val) in ranges.items():
            if key in data:
                value = data[key]
                if not (min_val <= value <= max_val):
                    logger.warning(f"Value out of range: {key}={value} (expected {min_val}-{max_val})")
                    return False
        
        return True
    
    def _validate_vehicle_id(self, vehicle_id: str) -> bool:
        """
        Validate vehicle ID format (basic check)
        """
        if not vehicle_id or len(vehicle_id) < 3:
            return False
        
        # Check for suspicious patterns
        suspicious = ['<', '>', 'script', 'SELECT', 'DROP', 'INSERT']
        return not any(pattern in vehicle_id for pattern in suspicious)
    
    def _detect_sql_injection(self, data_str: str) -> bool:
        """
        Basic SQL injection detection
        """
        sql_patterns = [
            "'; DROP TABLE",
            "' OR '1'='1",
            "'; DELETE FROM",
            "UNION SELECT",
            "<script>"
        ]
        
        data_upper = data_str.upper()
        return any(pattern.upper() in data_upper for pattern in sql_patterns)
    
    async def _log_security_event(self, event_type: str, request_data: Dict, 
                                   risk_assessment: str, action_taken: str, 
                                   reason: str) -> Dict:
        """
        Log security event to database and return result
        """
        # In production, would save to database
        # if self.db_session:
        #     audit = SecurityAudit(
        #         event_type=event_type,
        #         request_data=request_data,
        #         risk_assessment=risk_assessment,
        #         action_taken=action_taken
        #     )
        #     self.db_session.add(audit)
        #     await self.db_session.commit()
        
        logger.info(f"Security event: {event_type} - {risk_assessment} - {action_taken}")
        
        return {
            "approved": action_taken == "approved",
            "risk_assessment": risk_assessment,
            "reason": reason,
            "event_type": event_type
        }
