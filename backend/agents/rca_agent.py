from typing import Dict, List
import logging
import numpy as np
import faiss
import json
import os
from pathlib import Path

logger = logging.getLogger(__name__)

class RCAAgent:
    """
    Root Cause Analysis agent using FAISS vector search
    """
    
    def __init__(self):
        self.index = None
        self.cases = []
        self.dimension = 128  # Feature dimension for embeddings
        self.index_path = "/app/backend/ml/models/rca_faiss.index"
        self.cases_path = "/app/backend/ml/models/rca_cases.json"
        
        # Initialize with mock historical cases
        self._initialize_mock_cases()
        
        # Try to load existing index
        self._load_or_create_index()
    
    def _initialize_mock_cases(self):
        """
        Initialize with historical maintenance cases
        """
        self.cases = [
            {
                "case_id": "RCA-001",
                "component": "cooling_system",
                "symptoms": {
                    "engine_temperature": "high",
                    "temp_stress": "elevated",
                    "coolant_level": "low"
                },
                "root_cause": "Coolant leak in radiator hose",
                "solution": "Replace radiator hose and refill coolant. Check for additional leaks.",
                "occurrence_rate": 0.35
            },
            {
                "case_id": "RCA-002",
                "component": "fuel_system",
                "symptoms": {
                    "fuel_efficiency": "low",
                    "fuel_anomaly": "high",
                    "engine_performance": "reduced"
                },
                "root_cause": "Clogged fuel filter",
                "solution": "Replace fuel filter. Clean fuel injectors if necessary.",
                "occurrence_rate": 0.28
            },
            {
                "case_id": "RCA-003",
                "component": "brake_system",
                "symptoms": {
                    "brake_events": "frequent",
                    "brake_intensity": "high",
                    "brake_response": "delayed"
                },
                "root_cause": "Worn brake pads",
                "solution": "Replace brake pads and resurface rotors. Check brake fluid level.",
                "occurrence_rate": 0.42
            },
            {
                "case_id": "RCA-004",
                "component": "engine",
                "symptoms": {
                    "rpm": "irregular",
                    "rpm_speed_ratio": "abnormal",
                    "engine_noise": "increased"
                },
                "root_cause": "Faulty spark plugs",
                "solution": "Replace spark plugs and ignition coils. Check engine timing.",
                "occurrence_rate": 0.22
            },
            {
                "case_id": "RCA-005",
                "component": "electrical_system",
                "symptoms": {
                    "anomaly_score": "high",
                    "sensor_readings": "erratic",
                    "battery_voltage": "fluctuating"
                },
                "root_cause": "Weak battery or faulty alternator",
                "solution": "Test battery and alternator. Replace if necessary. Check electrical connections.",
                "occurrence_rate": 0.18
            },
            {
                "case_id": "RCA-006",
                "component": "cooling_system",
                "symptoms": {
                    "engine_temperature": "high",
                    "temp_stress": "critical",
                    "coolant_circulation": "poor"
                },
                "root_cause": "Faulty thermostat",
                "solution": "Replace thermostat. Flush cooling system and refill with fresh coolant.",
                "occurrence_rate": 0.25
            },
            {
                "case_id": "RCA-007",
                "component": "fuel_system",
                "symptoms": {
                    "fuel_efficiency": "very_low",
                    "fuel_pressure": "low",
                    "engine_starting": "difficult"
                },
                "root_cause": "Faulty fuel pump",
                "solution": "Replace fuel pump. Check fuel pressure regulator and fuel lines.",
                "occurrence_rate": 0.15
            },
            {
                "case_id": "RCA-008",
                "component": "general",
                "symptoms": {
                    "multiple_systems": "affected",
                    "diagnostic_codes": "multiple",
                    "performance": "degraded"
                },
                "root_cause": "ECU software issue or sensor malfunction",
                "solution": "Update ECU software. Run comprehensive diagnostics. Replace faulty sensors.",
                "occurrence_rate": 0.12
            }
        ]
    
    def _load_or_create_index(self):
        """
        Load existing FAISS index or create new one
        """
        Path(self.index_path).parent.mkdir(parents=True, exist_ok=True)
        
        if os.path.exists(self.index_path) and os.path.exists(self.cases_path):
            try:
                self.index = faiss.read_index(self.index_path)
                with open(self.cases_path, 'r') as f:
                    self.cases = json.load(f)
                logger.info(f"Loaded FAISS index with {self.index.ntotal} cases")
                return
            except Exception as e:
                logger.warning(f"Failed to load index: {e}. Creating new one.")
        
        # Create new index
        self._create_index()
    
    def _create_index(self):
        """
        Create FAISS index from cases
        """
        # Use simple L2 distance for similarity
        self.index = faiss.IndexFlatL2(self.dimension)
        
        # Generate embeddings for each case
        embeddings = []
        for case in self.cases:
            embedding = self._create_embedding(case['component'], case['symptoms'])
            embeddings.append(embedding)
        
        # Add to index
        embeddings_array = np.array(embeddings).astype('float32')
        self.index.add(embeddings_array)
        
        # Save index and cases
        faiss.write_index(self.index, self.index_path)
        with open(self.cases_path, 'w') as f:
            json.dump(self.cases, f, indent=2)
        
        logger.info(f"Created FAISS index with {len(self.cases)} cases")
    
    def _create_embedding(self, component: str, symptoms: Dict) -> np.ndarray:
        """
        Create vector embedding from component and symptoms
        Simple hash-based embedding for demo purposes
        In production, would use a proper embedding model
        """
        # Create a simple hash-based embedding
        embedding = np.zeros(self.dimension)
        
        # Component encoding (first 32 dimensions)
        component_hash = hash(component) % 32
        embedding[component_hash] = 1.0
        
        # Symptoms encoding (remaining dimensions)
        symptom_str = json.dumps(symptoms, sort_keys=True)
        for i, char in enumerate(symptom_str[:96]):
            idx = 32 + (ord(char) % 96)
            if idx < self.dimension:
                embedding[idx] += 0.1
        
        # Normalize
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
        
        return embedding
    
    async def analyze(self, component: str, symptoms: Dict) -> Dict:
        """
        Analyze symptoms and find similar historical cases
        
        Args:
            component: Predicted failing component
            symptoms: Dict of symptoms (risk_score, features, telemetry)
        
        Returns:
            Dict with RCA analysis results
        """
        try:
            # Create embedding for current case
            query_embedding = self._create_embedding(component, symptoms)
            query_embedding = query_embedding.reshape(1, -1).astype('float32')
            
            # Search for top 3 similar cases
            k = min(3, self.index.ntotal)
            distances, indices = self.index.search(query_embedding, k)
            
            # Get similar cases
            similar_cases = []
            for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
                if idx < len(self.cases):
                    case = self.cases[idx].copy()
                    case['similarity_score'] = float(1.0 / (1.0 + dist))  # Convert distance to similarity
                    similar_cases.append(case)
            
            # Determine most likely root cause
            if similar_cases:
                primary_case = similar_cases[0]
                root_cause_summary = primary_case['root_cause']
                recommended_solution = primary_case['solution']
                confidence = primary_case['similarity_score']
            else:
                root_cause_summary = "Unable to determine specific root cause. Comprehensive diagnostic required."
                recommended_solution = "Perform full system diagnostic at service center."
                confidence = 0.0
            
            result = {
                "component": component,
                "root_cause_summary": root_cause_summary,
                "recommended_solution": recommended_solution,
                "confidence": round(confidence, 3),
                "similar_historical_cases": [
                    {
                        "case_id": case['case_id'],
                        "root_cause": case['root_cause'],
                        "solution": case['solution'],
                        "similarity": round(case['similarity_score'], 3),
                        "occurrence_rate": case['occurrence_rate']
                    }
                    for case in similar_cases
                ],
                "analysis_method": "FAISS vector similarity search"
            }
            
            logger.info(f"RCA analysis completed for {component}: {root_cause_summary}")
            return result
            
        except Exception as e:
            logger.error(f"RCA analysis failed: {str(e)}")
            return {
                "component": component,
                "root_cause_summary": "Analysis failed",
                "recommended_solution": "Contact service center for diagnostic",
                "confidence": 0.0,
                "error": str(e)
            }
