# 01 — Scalability

## 1. Objective

Understand scalability in system design through practical implementation of multiple backend instances, load balancing, failure simulation, and automatic failover.

## 2. Concepts Covered

- Vertical Scaling
- Horizontal Scaling
- Process-level Failure Isolation
- Environment-based Configuration
- N+1 Redundancy
- Capacity Planning
- Reverse Proxy
- Load Balancing
- Round Robin
- Weighted Round Robin
- Passive Health Checks
- Automatic Failover
- Server Recovery

## 3. Tech Stack

- Python
- FastAPI
- Uvicorn
- Nginx
- Docker
- Docker Compose
- cURL

## 4. Architecture

### Phase 1: Horizontal Scaling Without Load Balancer

```text
              Client
             /  |  \
            /   |   \
     Server 1   |   Server 3
       :8001    |     :8003
             Server 2
               :8002
```

Multiple instances of the same FastAPI application run independently on different ports.

Each instance is identified using the `SERVER_ID` environment variable.

### Phase 2: Horizontal Scaling With Load Balancer

```text
                 Client
                    |
              localhost:8080
                    |
             +--------------+
             |    Nginx     |
             | Load Balancer|
             |    Docker    |
             +--------------+
               /     |     \
              /      |      \
        Server 1  Server 2  Server 3
          :8001     :8002     :8003
         Weight 1  Weight 2  Weight 3
```

Nginx acts as a single entry point and distributes incoming requests across multiple backend instances.

Nginx runs inside a Docker container, while the FastAPI instances run on the host machine.

The container communicates with the host applications using `host.docker.internal`.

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
SERVER_ID=1 uvicorn main:app --host 0.0.0.0 --port 8001
```

```bash
SERVER_ID=2 uvicorn main:app --host 0.0.0.0 --port 8002
```

```bash
SERVER_ID=3 uvicorn main:app --host 0.0.0.0 --port 8003
```

## 7. API Endpoint

**GET** `/api/hello`

Example response:

```json
{
  "message": "Hello from Server 1"
}
```

## 8. Nginx Load Balancer

### 8.1 Round Robin Configuration

Round Robin distributes incoming requests sequentially across available backend servers with equal weights.

```nginx
worker_processes 1;

events {}

http {
    upstream backend_servers {
        server host.docker.internal:8001;
        server host.docker.internal:8002;
        server host.docker.internal:8003;
    }

    server {
        listen 80;

        location / {
            proxy_pass http://backend_servers;
        }
    }
}
```

### 8.2 Weighted Round Robin Configuration

Weighted Round Robin distributes requests proportionally to the configured server weights.

```nginx
worker_processes 1;

events {}

http {
    upstream backend_servers {
        server host.docker.internal:8001 weight=1;
        server host.docker.internal:8002 weight=2;
        server host.docker.internal:8003 weight=3;
    }

    server {
        listen 80;

        location / {
            proxy_pass http://backend_servers;
        }
    }
}
```

### 8.3 Docker Compose

```yaml
services:
  nginx:
    image: nginx:alpine
    container_name: nginx-load-balancer
    ports:
      - "8080:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
```

Start Nginx:

```bash
docker compose up -d
```

Validate the configuration:

```bash
docker compose exec nginx nginx -t
```

Reload Nginx after configuration changes:

```bash
docker compose exec nginx nginx -s reload
```

Access the application through the load balancer:

```bash
curl http://localhost:8080/api/hello
```

## 9. Experiments and Observations

### Experiment 1: Multiple Application Instances

Verified the availability of three independent application instances using cURL.

| Instance | Port | Result |
|---|---|---|
| Server 1 | 8001 | Successful |
| Server 2 | 8002 | Successful |
| Server 3 | 8003 | Successful |

### Experiment 2: Server Failure Without Load Balancer

Stopped Server 2 and attempted to access its API directly.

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

### Experiment 4: Round Robin Load Balancing

Sent sequential requests through Nginx.

Observed request distribution:

```text
Server 1
Server 2
Server 3
Server 1
Server 2
Server 3
Server 1
Server 2
```

Requests were distributed sequentially across the three available backend instances.

### Experiment 5: Weighted Round Robin

Configured server weights:

| Server | Weight | Expected Traffic |
|---|---:|---:|
| Server 1 | 1 | 16.67% |
| Server 2 | 2 | 33.33% |
| Server 3 | 3 | 50% |

Sent 60 requests through the load balancer:

```bash
for i in {1..60}; do
    curl -s http://localhost:8080/api/hello
    echo
done | sort | uniq -c
```

Observed output:

```text
10 {"message":"Hello from Server 1"}
20 {"message":"Hello from Server 2"}
30 {"message":"Hello from Server 3"}
```

The observed distribution matched the expected weight ratio of 1:2:3.

### Experiment 6: Automatic Failover

Stopped Server 3 while keeping Nginx and the remaining backend instances running.

Sent another 60 requests through the load balancer.

Observed output:

```text
20 {"message":"Hello from Server 1"}
40 {"message":"Hello from Server 2"}
```

All 60 requests received responses from the remaining servers, maintaining the weight ratio of 1:2.

Nginx can detect upstream connection failures using passive health checks and retry eligible requests on healthy backend instances.

### Experiment 7: Automatic Server Reintegration

Restarted Server 3 without restarting Nginx.

Immediately sent 60 requests.

Observed output:

```text
11 {"message":"Hello from Server 1"}
21 {"message":"Hello from Server 2"}
28 {"message":"Hello from Server 3"}
```

Repeated the experiment:

```text
10 {"message":"Hello from Server 1"}
20 {"message":"Hello from Server 2"}
30 {"message":"Hello from Server 3"}
```

The recovered server automatically rejoined the load balancing pool.

The initial variation may be attributed to temporary upstream exclusion, effective-weight recovery, or scheduling state. The exact internal cause was not independently verified.

### Experiment Summary

| Scenario | Server 1 | Server 2 | Server 3 | Total |
|---|---:|---:|---:|---:|
| Normal operation | 10 | 20 | 30 | 60 |
| Server 3 failure | 20 | 40 | 0 | 60 |
| Immediate recovery | 11 | 21 | 28 | 60 |
| Stable recovery | 10 | 20 | 30 | 60 |

## 10. Passive Health Checks

Nginx uses passive health checks to detect upstream failures while processing actual requests.

Default upstream failure-handling parameters:

| Parameter | Default | Description |
|---|---|---|
| `max_fails` | 1 | Number of qualifying failures before temporary exclusion |
| `fail_timeout` | 10s | Failure observation window and temporary exclusion duration |

Failure-handling workflow:

```text
Client Request
      |
Load Balancer
      |
Backend Connection Failure
      |
Retry Eligible Healthy Backend
      |
Successful Response (if retry succeeds)
```

After the exclusion period expires, Nginx can attempt to communicate with the unavailable server again.

If the server has recovered, it can automatically resume receiving traffic.

## 11. Troubleshooting

### Issue: Incorrect Weighted Request Distribution

Expected distribution:

```text
Server 1: 10
Server 2: 20
Server 3: 30
```

Initial observed distribution:

```text
Server 1: 24
Server 2: 36
Server 3: 0
```

### Root Cause

An incorrect upstream port (`8000` instead of `8003`) was configured for Server 3.

### Debugging Approach

Check backend availability:

```bash
curl http://localhost:8003/api/hello
```

Inspect Nginx configuration:

```bash
docker compose exec nginx nginx -T
```

Inspect container logs:

```bash
docker compose logs --tail=50 nginx
```

Check connectivity from inside the container:

```bash
docker compose exec nginx wget -qO- \
  http://host.docker.internal:8003/api/hello
```

### Resolution

Corrected the upstream port configuration and verified the expected weighted request distribution.

### Key Takeaway

Successful HTTP responses do not necessarily indicate that every backend instance is healthy or correctly configured.

## 12. Key Learnings

- Horizontal scaling involves adding more application instances.
- Vertical scaling involves increasing the resources of existing instances.
- Environment variables allow the same application code to run with different configurations.
- Redundancy helps maintain sufficient capacity during server failures.
- Capacity planning determines the number of instances required for a workload.
- A reverse proxy provides an intermediary between clients and backend servers.
- A load balancer provides a single entry point and distributes incoming traffic.
- Round Robin distributes requests sequentially.
- Weighted Round Robin distributes requests proportionally to server weights.
- Passive health checks detect failures through actual request processing.
- Automatic failover redirects eligible requests to healthy backend instances.
- Recovered servers can automatically rejoin the load balancing pool.
- Failover does not guarantee availability if the remaining servers lack sufficient capacity.
- Load balancing does not automatically restart failed backend processes.

## 13. Current Limitations

- All backend instances run on a single physical machine.
- Nginx remains a single point of failure.
- Backend process recovery is performed manually.
- Active health checks have not been implemented.
- No automatic scaling mechanism has been implemented.
- Server weights simulate different capacities rather than representing measured hardware capacity.
- Requests are sent sequentially rather than concurrently.
- No throughput, latency, or maximum capacity benchmarking has been conducted.

## 14. Implementation Progress

- [x] Vertical and Horizontal Scaling
- [x] Multiple Backend Instances
- [x] Server Failure Simulation
- [x] Nginx Reverse Proxy
- [x] Docker Compose Integration
- [x] Round Robin
- [x] Weighted Round Robin
- [x] Passive Health Checks
- [x] Automatic Failover
- [x] Automatic Server Reintegration
- [ ] Least Connections
- [ ] Weighted Least Connections
- [ ] IP Hash Routing
- [ ] Generic Hash-based Routing
- [ ] Load Balancing Algorithms in Python
- [ ] Consistent Hashing
- [ ] Concurrent Request Simulation
- [ ] Performance Benchmarking
- [ ] Load Balancer Redundancy