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
- Least Connections
- Weighted Least Connections (theory)
- IP Hash and Sticky Sessions
- Concurrent Request Simulation
- Local Session Storage and Session Loss
- Generic Hash Routing (theory)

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
             /  |  \\
            /   |   \\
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
               /     |     \\
              /      |      \\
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

## 7. API Endpoints

****GET**** `/api/hello`

Example response:

```json
{
  "message": "Hello from Server 1"
}
```

### Additional endpoints (Day 5)

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/slow?delay=5` | Simulate a long-running request using `await asyncio.sleep(delay)` |
| POST | `/api/login` | Create a UUID session in local memory and return an HttpOnly cookie |
| GET | `/api/profile` | Read the cookie and return 200 if the session exists, otherwise 401 |

Each FastAPI process maintains its own `sessions = {}` dictionary. The login endpoint is a simulation without credential validation or session expiry; it must not be exposed publicly.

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

### 8.4 Least Connections

Replace only the upstream block (keep the existing `http` and `server` blocks):

```nginx
upstream backend_servers {
    least_conn;
    server host.docker.internal:8001;
    server host.docker.internal:8002;
    server host.docker.internal:8003;
}
```

Selects the server with the fewest active connections for equal weights. Ties use weighted Round Robin. Sequential requests may therefore look like Round Robin.

### 8.5 Weighted Least Connections (theory)

```nginx
upstream backend_servers {
    least_conn;
    server host.docker.internal:8001 weight=1;
    server host.docker.internal:8002 weight=2;
    server host.docker.internal:8003 weight=4;
}
```

Selection considers active connections divided by configured weight. For connection counts 4, 6, 8 and weights 1, 2, 4, the ratios are 4, 3, 2; Server 3 is selected. Weights are configured, not automatically measured. This configuration was discussed but not tested.

### 8.6 IP Hash

```nginx
upstream backend_servers {
    ip_hash;
    server host.docker.internal:8001;
    server host.docker.internal:8002;
    server host.docker.internal:8003;
}
```

Provides client-IP-based affinity while the backend pool remains stable. Nginx uses the first three octets of an IPv4 address or the entire IPv6 address. Shared IP addresses and changing client IPs can limit affinity and distribution.

### 8.7 Generic Hash Routing (theory; practical pending)

```nginx
upstream backend_servers {
    hash $http_x_user_id;
    server host.docker.internal:8001;
    server host.docker.internal:8002;
    server host.docker.internal:8003;
}
```

A configurable key can provide routing affinity. A client-supplied user ID is not proof of authentication. Consistent hashing is a separate future topic.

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

### Experiment 8: Least Connections with Concurrent Requests

With `least_conn` enabled and all three servers running:

```bash
curl -s "http://localhost:8080/api/slow?delay=20" &
sleep 0.2
curl -s "http://localhost:8080/api/slow?delay=2" &
sleep 0.2
curl -s "http://localhost:8080/api/slow?delay=10" &
sleep 4
curl -s "http://localhost:8080/api/slow?delay=1" &
wait
```

| Request | Delay | Observed server |
|---|---:|---|
| 1 | 20s | 1 |
| 2 | 2s | 2 |
| 3 | 10s | 3 |
| 4 | 1s | 2 |

The fourth request reached Server 2 after its previous request completed. The other two requests were still active. Responses appeared in completion order. A controlled comparison with Round Robin was not completed because the second run still had `least_conn` enabled.

### Experiment 9: IP Hash Routing and Failover

```bash
for i in {1..10}; do
    curl -s http://localhost:8080/api/hello
    echo
done
```

All 10 requests reached Server 1. After stopping Server 1, all 10 reached Server 3. This demonstrates affinity and failover in the local lab.

### Experiment 10: Local Session Isolation

```bash
curl -i -c cookies.txt -X POST http://localhost:8001/api/login
curl -i -b cookies.txt http://localhost:8001/api/profile
curl -i -b cookies.txt http://localhost:8002/api/profile
```

Server 1 returned 200 OK; Server 2 returned 401 Unauthorized with the same cookie. The session existed only in Server 1's memory.

### Experiment 11: Round Robin with Local Sessions

Enable Round Robin, validate and reload Nginx, then log in through port 8080:

```bash
curl -i -c cookies.txt -X POST http://localhost:8080/api/login
for i in {1..6}; do
    curl -s -b cookies.txt -w "\nHTTP Status: %{http_code}\n" http://localhost:8080/api/profile
    echo
done
```

Observed profile responses: Server 1 (200), Server 2 (401), Server 3 (401), repeated twice. Only 2 of 6 requests succeeded.

### Experiment 12: IP Hash with Local Sessions

Enable `ip_hash`, validate and reload Nginx, log in again through port 8080, and repeat the six profile requests. Stable routing keeps the session accessible on the backend that created it. Successful operation was confirmed during the lab, but the normal-operation response transcript was not supplied.

### Experiment 13: Session Loss During Backend Failure

Stop Server 1 while retaining the existing cookie. Repeat the profile requests without logging in again.

All six requests in the final IP Hash failure test reached Server 3 and returned 401. An earlier failure run alternated between Servers 2 and 3; its active configuration was not verified.

### Experiment 14: Session Loss After Backend Recovery

Restart Server 1, allow the passive exclusion period to expire, and repeat the profile requests with the old cookie.

All six requests reached Server 1 and returned 401. Restarting the process recreated an empty session dictionary. Server recovery does not imply data recovery.

### Session experiment summary

| Scenario | Observed result |
|---|---|
| Direct access to session owner | 200 |
| Direct access to another server | 401 |
| Round Robin | 2/6 successful |
| IP Hash, stable pool | Affinity confirmed; exact success count not recorded |
| IP Hash, Server 1 stopped | 0/6 successful; all reached Server 3 |
| Server 1 restarted | 0/6 successful; all reached Server 1 |

Shared session storage such as Redis can make sessions accessible to all backend instances, provided the shared store remains available. This solution has not yet been implemented.

### Experiment Summary (Weighted Round Robin)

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
docker compose exec nginx wget -qO- \\
  http://host.docker.internal:8003/api/hello
```

### Resolution

Corrected the upstream port configuration and verified the expected weighted request distribution.

### Key Takeaway

Successful HTTP responses do not necessarily indicate that every backend instance is healthy or correctly configured.

### Issue: Login returned 500 Internal Server Error

The login code used `session[session_id]` instead of the declared `sessions[session_id]`. Correct the variable name and restart Uvicorn to load the updated code. Subsequent profile tests succeeded on the session-owning server. The original traceback was not captured.

### Issue: Round Robin comparison behaved like Least Connections

`docker compose exec nginx nginx -T` showed that `least_conn;` was still enabled. Inspect the container configuration, validate it, and reload after changes. The corrected comparison remains pending.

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

- Least Connections considers active connections, not direct CPU or memory utilization.
- Sticky Sessions provide routing affinity, not session sharing or persistence.
- Each backend process has independent memory.
- A valid cookie cannot restore a session that no longer exists.
- Backend availability and session availability are separate concerns.

## 13. Current Limitations

- All backend instances run on a single physical machine.
- Nginx remains a single point of failure.
- Backend process recovery is performed manually.
- Active health checks have not been implemented.
- No automatic scaling mechanism has been implemented.
- Server weights simulate different capacities rather than representing measured hardware capacity.
- Concurrent requests have been simulated, but no sustained load test has been performed.
- Authentication is simulated and local sessions are lost on process restart.
- Shared Redis sessions and Generic Hash Routing have not been implemented.
- Weighted Least Connections and the controlled Round Robin comparison remain untested.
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
- [x] Least Connections
- [ ] Weighted Least Connections (theory completed; practical pending)
- [x] IP Hash Routing
- [x] Sticky Sessions and Local Session Isolation
- [x] Session Loss During Failure and Recovery
- [ ] Shared Redis Session Storage
- [ ] Generic Hash-based Routing (theory completed; practical pending)
- [ ] Load Balancing Algorithms in Python
- [ ] Consistent Hashing
- [x] Concurrent Request Simulation
- [ ] Performance Benchmarking
- [ ] Load Balancer Redundancy

## 15. Local Lab Safety and Cleanup

Keep this simulated login service local. Do not commit `cookies.txt` or real session credentials. Add `cookies.txt` to `.gitignore`, remove the test cookie file when finished, stop the FastAPI processes, and run `docker compose down` when the lab is no longer needed. For local-only Nginx access, use `127.0.0.1:8080:80` as the Compose port mapping.
