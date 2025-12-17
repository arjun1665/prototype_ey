import React, { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2, AlertTriangle, CheckCircle2, Activity } from 'lucide-react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const Dashboard = () => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  
  // Form state
  const [formData, setFormData] = useState({
    customer_id: 'CUST-001',
    vehicle_id: 'VEH-0042',
    speed: '85',
    engine_temperature: '105',
    fuel_efficiency: '11.2',
    ambient_temperature: '28',
    rpm: '3200',
    brake_events: '4',
    anomaly_score: '0.65'
  });

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const telemetry = {
        vehicle_id: formData.vehicle_id,
        speed: parseFloat(formData.speed),
        engine_temperature: parseFloat(formData.engine_temperature),
        fuel_efficiency: parseFloat(formData.fuel_efficiency),
        ambient_temperature: parseFloat(formData.ambient_temperature),
        rpm: parseFloat(formData.rpm),
        brake_events: parseInt(formData.brake_events),
        anomaly_score: parseFloat(formData.anomaly_score),
        timestamp: new Date().toISOString()
      };

      const response = await axios.post(`${BACKEND_URL}/api/orchestrate`, {
        telemetry,
        customer_id: formData.customer_id
      });

      setResult(response.data.result);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (level) => {
    const colors = {
      low: 'bg-green-100 text-green-800 border-green-300',
      medium: 'bg-yellow-100 text-yellow-800 border-yellow-300',
      high: 'bg-orange-100 text-orange-800 border-orange-300',
      critical: 'bg-red-100 text-red-800 border-red-300'
    };
    return colors[level] || colors.medium;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      {/* Header */}
      <div className="bg-white border-b border-slate-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-6 py-6">
          <div className="flex items-center space-x-3">
            <div className="bg-gradient-to-br from-blue-600 to-indigo-600 p-3 rounded-xl shadow-lg">
              <Activity className="w-7 h-7 text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-slate-900" data-testid="dashboard-title">
                Predictive Maintenance System
              </h1>
              <p className="text-sm text-slate-600 mt-1">AI-powered vehicle health monitoring</p>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Form */}
          <Card className="p-6 shadow-xl border-0 bg-white" data-testid="telemetry-form">
            <h2 className="text-2xl font-bold text-slate-900 mb-6 flex items-center space-x-2">
              <span>Vehicle Telemetry</span>
            </h2>
            
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="customer_id" className="text-sm font-medium text-slate-700">Customer ID</Label>
                  <Input
                    id="customer_id"
                    name="customer_id"
                    value={formData.customer_id}
                    onChange={handleInputChange}
                    className="mt-1"
                    data-testid="customer-id-input"
                  />
                </div>
                <div>
                  <Label htmlFor="vehicle_id" className="text-sm font-medium text-slate-700">Vehicle ID</Label>
                  <Input
                    id="vehicle_id"
                    name="vehicle_id"
                    value={formData.vehicle_id}
                    onChange={handleInputChange}
                    className="mt-1"
                    data-testid="vehicle-id-input"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="speed" className="text-sm font-medium text-slate-700">Speed (km/h)</Label>
                  <Input
                    id="speed"
                    name="speed"
                    type="number"
                    step="0.1"
                    value={formData.speed}
                    onChange={handleInputChange}
                    className="mt-1"
                    data-testid="speed-input"
                  />
                </div>
                <div>
                  <Label htmlFor="engine_temperature" className="text-sm font-medium text-slate-700">Engine Temp (°C)</Label>
                  <Input
                    id="engine_temperature"
                    name="engine_temperature"
                    type="number"
                    step="0.1"
                    value={formData.engine_temperature}
                    onChange={handleInputChange}
                    className="mt-1"
                    data-testid="engine-temp-input"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="fuel_efficiency" className="text-sm font-medium text-slate-700">Fuel Eff (km/l)</Label>
                  <Input
                    id="fuel_efficiency"
                    name="fuel_efficiency"
                    type="number"
                    step="0.1"
                    value={formData.fuel_efficiency}
                    onChange={handleInputChange}
                    className="mt-1"
                    data-testid="fuel-efficiency-input"
                  />
                </div>
                <div>
                  <Label htmlFor="ambient_temperature" className="text-sm font-medium text-slate-700">Ambient Temp (°C)</Label>
                  <Input
                    id="ambient_temperature"
                    name="ambient_temperature"
                    type="number"
                    step="0.1"
                    value={formData.ambient_temperature}
                    onChange={handleInputChange}
                    className="mt-1"
                    data-testid="ambient-temp-input"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="rpm" className="text-sm font-medium text-slate-700">RPM</Label>
                  <Input
                    id="rpm"
                    name="rpm"
                    type="number"
                    value={formData.rpm}
                    onChange={handleInputChange}
                    className="mt-1"
                    data-testid="rpm-input"
                  />
                </div>
                <div>
                  <Label htmlFor="brake_events" className="text-sm font-medium text-slate-700">Brake Events</Label>
                  <Input
                    id="brake_events"
                    name="brake_events"
                    type="number"
                    value={formData.brake_events}
                    onChange={handleInputChange}
                    className="mt-1"
                    data-testid="brake-events-input"
                  />
                </div>
              </div>

              <div>
                <Label htmlFor="anomaly_score" className="text-sm font-medium text-slate-700">Anomaly Score (0-1)</Label>
                <Input
                  id="anomaly_score"
                  name="anomaly_score"
                  type="number"
                  step="0.01"
                  min="0"
                  max="1"
                  value={formData.anomaly_score}
                  onChange={handleInputChange}
                  className="mt-1"
                  data-testid="anomaly-score-input"
                />
              </div>

              <Button
                type="submit"
                disabled={loading}
                className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white py-6 text-lg font-semibold shadow-lg"
                data-testid="analyze-button"
              >
                {loading ? (
                  <>
                    <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Activity className="w-5 h-5 mr-2" />
                    Run Predictive Analysis
                  </>
                )}
              </Button>
            </form>
          </Card>

          {/* Results */}
          <div className="space-y-6">
            {error && (
              <Alert className="border-red-300 bg-red-50" data-testid="error-alert">
                <AlertTriangle className="w-5 h-5 text-red-600" />
                <AlertDescription className="text-red-800 ml-2">
                  {error}
                </AlertDescription>
              </Alert>
            )}

            {result && (
              <div className="space-y-6" data-testid="results-container">
                {/* Prediction Card */}
                {result.prediction && (
                  <Card className="p-6 shadow-xl border-0 bg-white" data-testid="prediction-card">
                    <h3 className="text-xl font-bold text-slate-900 mb-4">Prediction Results</h3>
                    <div className="space-y-3">
                      <div className="flex items-center justify-between p-4 bg-slate-50 rounded-lg">
                        <span className="text-sm font-medium text-slate-700">Risk Level</span>
                        <Badge className={`${getRiskColor(result.prediction.risk_level)} px-4 py-1.5 text-sm font-bold`} data-testid="risk-level-badge">
                          {result.prediction.risk_level.toUpperCase()}
                        </Badge>
                      </div>
                      <div className="flex items-center justify-between p-4 bg-slate-50 rounded-lg">
                        <span className="text-sm font-medium text-slate-700">Risk Score</span>
                        <span className="text-2xl font-bold text-slate-900" data-testid="risk-score">
                          {(result.prediction.risk_score * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div className="flex items-center justify-between p-4 bg-slate-50 rounded-lg">
                        <span className="text-sm font-medium text-slate-700">Component</span>
                        <span className="text-lg font-semibold text-slate-900" data-testid="predicted-component">
                          {result.prediction.predicted_component.replace(/_/g, ' ').toUpperCase()}
                        </span>
                      </div>
                      <div className="flex items-center justify-between p-4 bg-slate-50 rounded-lg">
                        <span className="text-sm font-medium text-slate-700">Confidence</span>
                        <span className="text-lg font-semibold text-slate-900">
                          {(result.prediction.confidence * 100).toFixed(1)}%
                        </span>
                      </div>
                    </div>
                  </Card>
                )}

                {/* Booking Card */}
                {result.booking && result.booking.status === 'booked' && (
                  <Card className="p-6 shadow-xl border-0 bg-green-50" data-testid="booking-card">
                    <div className="flex items-start space-x-3 mb-4">
                      <CheckCircle2 className="w-6 h-6 text-green-600 mt-1" />
                      <div>
                        <h3 className="text-xl font-bold text-green-900">Service Booked</h3>
                        <p className="text-sm text-green-700 mt-1">{result.booking.message}</p>
                      </div>
                    </div>
                    <div className="space-y-2 mt-4 bg-white rounded-lg p-4">
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Booking ID:</span>
                        <span className="text-sm font-mono font-semibold text-slate-900" data-testid="booking-id">
                          {result.booking.booking_id.slice(0, 8)}...
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Service Center:</span>
                        <span className="text-sm font-semibold text-slate-900">
                          {result.booking.slot_details.service_center}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Date & Time:</span>
                        <span className="text-sm font-semibold text-slate-900" data-testid="booking-datetime">
                          {result.booking.slot_details.date} {result.booking.slot_details.time}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Distance:</span>
                        <span className="text-sm font-semibold text-slate-900">
                          {result.booking.slot_details.distance_km} km
                        </span>
                      </div>
                    </div>
                  </Card>
                )}

                {/* RCA Card */}
                {result.rca_analysis && (
                  <Card className="p-6 shadow-xl border-0 bg-white" data-testid="rca-card">
                    <h3 className="text-xl font-bold text-slate-900 mb-4">Root Cause Analysis</h3>
                    <div className="space-y-4">
                      <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
                        <p className="text-sm font-medium text-blue-900 mb-2">Root Cause:</p>
                        <p className="text-sm text-blue-800" data-testid="root-cause">
                          {result.rca_analysis.root_cause_summary}
                        </p>
                      </div>
                      <div className="p-4 bg-indigo-50 rounded-lg border border-indigo-200">
                        <p className="text-sm font-medium text-indigo-900 mb-2">Recommended Solution:</p>
                        <p className="text-sm text-indigo-800" data-testid="recommended-solution">
                          {result.rca_analysis.recommended_solution}
                        </p>
                      </div>
                      <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg">
                        <span className="text-sm text-slate-600">Analysis Confidence:</span>
                        <span className="text-sm font-semibold text-slate-900">
                          {(result.rca_analysis.confidence * 100).toFixed(1)}%
                        </span>
                      </div>
                    </div>
                  </Card>
                )}
              </div>
            )}

            {!result && !error && !loading && (
              <Card className="p-12 shadow-xl border-0 bg-white text-center" data-testid="empty-state">
                <Activity className="w-16 h-16 text-slate-300 mx-auto mb-4" />
                <p className="text-slate-500 text-lg">Enter vehicle telemetry data to start analysis</p>
              </Card>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
