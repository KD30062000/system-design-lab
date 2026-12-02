# 01 — Scalability

## 1. Objective

Understand scalability in system design through practical implementation of multiple backend instances and failure simulation.

## 2. Concepts Covered

- Vertical Scaling
- Horizontal Scaling
- Process-level Failure Isolation
- Environment-based Configuration
- N+1 Redundancy
- Capacity Planning
- Need for Load Balancing

## 3. Tech Stack

- Python
- FastAPI
- Uvicorn
- cURL

## 4. Architecture

```text
              Client
             /   |   \
            /    |    \
       Server 1  |  Server 3
        :8001    |    :8003
              Server 2
               :8002
```

Multiple instances of the same FastAPI application run independently on different ports.

Each instance is identified using the `SERVER_ID` environment variable.

## 5. Setup and Installation

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 6. Running Multiple Instances

Run the following commands in separate terminals:

```bash
SERVER_ID=1 uvicorn main:app --port 8001
```

```bash
SERVER_ID=2 uvicorn main:app --port 8002
```

```bash
SERVER_ID=3 uvicorn main:app --port 8003
```

## 7. API Endpoint

**GET** `/api/hello`

Example response:

```json
{
  "message": "Hello from Server 1"
}
```

## 8. Experiments and Observations

### Experiment 1: Multiple Application Instances

Verified the availability of three independent application instances using cURL.

| Instance | Port | Result |
|---|---|---|
| Server 1 | 8001 | Successful |
| Server 2 | 8002 | Successful |
| Server 3 | 8003 | Successful |

### Experiment 2: Server Failure Simulation

Stopped Server 2 and attempted to access its API.

Observed error:

```text
curl: (7) Failed to connect to localhost port 8002
```

### Experiment 3: Server Recovery

Restarted Server 2 and verified that the API became accessible again.

```json
{
  "message": "Hello from Server 2"
}
```

## 9. Key Learnings

- Horizontal scaling involves adding more application instances.
- Vertical scaling involves increasing the resources of existing instances.
- Environment variables allow the same application code to run with different configurations.
- Redundancy helps maintain sufficient capacity during server failures.
- Capacity planning helps determine the number of instances required for a given workload.
- A load balancer provides a single entry point and distributes requests across backend instances.

## 10. Current Limitations

- All instances run on a single physical machine.
- No automatic request distribution.
- No automatic failover.
- No automated health checks.
- No performance benchmarking has been conducted.

## 11. Upcoming Implementation

- Nginx Load Balancer
- Round Robin Algorithm
- Weighted Round Robin Algorithm
- Health Checks
- Fault Tolerance
- Performance Benchmarking