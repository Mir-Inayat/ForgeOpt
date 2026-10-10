# ShipyardOS Runbook

This runbook provides operational instructions for deploying and interacting with the ForgeOpt ShipyardOS event-driven architecture.

## 🚀 Starting the Environment

The platform is fully containerized. To spin up the API gateway, message broker, worker nodes, and databases, use `docker-compose`:

```bash
# Build and start all services in detached mode
docker-compose up -d --build

# View logs for the API and workers
docker-compose logs -f
```

The REST API will be available at `http://localhost:8000`.

---

## 🔄 Interacting with the API

You can interact with the ShipyardOS API using `curl` or any HTTP client.

### 1. Upload an Instance
First, upload a problem instance containing bay layouts and block requirements.

```bash
curl -X POST http://localhost:8000/api/v1/instances \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Yard",
    "bays": [],
    "blocks": []
  }'
```
**Response:**
```json
{
  "instance_id": "c85b1...uuid",
  "status": "CREATED"
}
```

### 2. Start Global Optimization
Using the `instance_id`, start a background optimization job.

```bash
curl -X POST http://localhost:8000/api/v1/plans \
  -H "Content-Type: application/json" \
  -d '{
    "instance_id": "<INSTANCE_ID>",
    "time_budget_seconds": 60
  }'
```
**Response:**
```json
{
  "job_id": "j94b...uuid",
  "plan_id": "<PLAN_ID>",
  "status": "STARTED"
}
```

### 3. Stream Telemetry via WebSocket
While the optimization is running, connect to the WebSocket stream to view real-time convergence and Digital Twin telemetry.

```bash
# Example using websocat
websocat ws://localhost:8000/api/v1/ws/plans/<PLAN_ID>/stream
```

### 4. Retrieve Plan Details
Once optimization completes, retrieve the full spatial-temporal schedule.

```bash
curl http://localhost:8000/api/v1/plans/<PLAN_ID>
```

---

## 💥 Triggering Disruptions

ShipyardOS supports on-the-fly schedule repairs. When a real-world issue occurs, inject a disruption event targeting a specific `plan_id`.

### Example: Crane Failure (Resource Outage)
```bash
curl -X POST http://localhost:8000/api/v1/plans/<PLAN_ID>/disruptions \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": "disrupt-01",
    "event_type": "RESOURCE_OUTAGE",
    "timestamp": 1700000000,
    "bay_id": "BAY-1",
    "crane_id": "CRANE-A",
    "start_time": 200,
    "end_time": null,
    "speed_factor": 0.0
  }'
```

The system will calculate the Blast Radius, freeze unaffected blocks, and dispatch a Warm-Start Reactive ALNS job to repair the schedule. Connect to the WebSocket stream to monitor the localized replanning.

## 🛑 Stopping the Environment

To shut down all services and clean up containers:

```bash
docker-compose down
```
