# Investment Fund Management System
 
A microservices backend for managing an investment fund. Employees create buy and sell orders, a director picks a group of voters, and the approval is decided by a majority vote on an Ethereum smart contract. Approved orders update the fund's asset portfolio.
 
Built as a project for the *Infrastructure for E-Commerce* (IEP) course at the School of Electrical Engineering, University of Belgrade.
 
## Features
 
- **Role-based authentication** with JWT (`employee` and `director` roles)
- **Asset search** with filters on name, category, buying/selling date and custom `info` fields
- **Order workflow**: buy and sell orders are queued in Redis until the director opens a vote
- **On-chain approval**: each order gets its own `Voting` smart contract (Solidity 0.8.18) deployed to Ganache; a majority of voters decides the outcome
- **Background poller** that listens for the `VotingCompleted` event and applies approved orders to MongoDB
- **Reporting**: spent and earned amounts per asset category
- **Container-ready**: Dockerfiles for every service and Kubernetes manifests for the whole stack
 
## Architecture
 
| Service | Stack | Port | Responsibility |
|---|---|---|---|
| `auth` | Flask, SQLAlchemy, PostgreSQL | 5000 | Registration, login, account deletion, JWT issuing |
| `employee` | Flask, MongoDB, Redis | 5001 | Asset search, creating buy/sell orders |
| `director` | Flask, MongoDB, Redis, web3.py | 5002 | Pending orders, voting, reports |
| `ganache-cli` | Ganache | 8545 | Local Ethereum blockchain |
| `redis-logger` | Python | n/a | Optional debug pod that dumps Redis contents |
 
### Order lifecycle
 
```
Employee                     Director                        Blockchain
   |                            |                                 |
   |-- create order ----------->| (stored in Redis: order:<uuid>) |
   |                            |                                 |
   |                  POST /decision (uuid, voters)               |
   |                            |-- deploy Voting contract ------>|
   |                            |<-- unsigned approve/reject txs -|
   |                            |                                 |
   |            voters sign and send their vote transactions ---->|
   |                            |                                 |
   |        background poller sees VotingCompleted(isApproved)    |
   |                            |                                 |
   |      approved BUY  -> new asset inserted into MongoDB        |
   |      approved SELL -> selling price and date set on asset    |
```
 
## API overview
 
### Auth service (`:5000`)
 
| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/register` | public | Register a new employee |
| POST | `/login` | public | Returns a JWT access token |
| POST | `/delete` | authenticated | Deletes the current user |
 
### Employee service (`:5001`), role `employee`
 
| Method | Endpoint | Description |
|---|---|---|
| POST | `/search` | Search assets by `name`, `category`, `buying_date`, `selling_date`, `info_filters` |
| POST | `/create_buy_order` | Create a buy order (`name`, `categories`, `buying_price`, `info`) |
| POST | `/create_sell_order` | Create a sell order (`id`, `selling_price`) |
 
### Director service (`:5002`), role `director`
 
| Method | Endpoint | Description |
|---|---|---|
| GET | `/pending_orders` | List orders waiting for a decision |
| POST | `/decision` | Open a vote for an order (`uuid`, `voters` with an odd number of addresses) |
| GET | `/report` | Spent and earned amounts per category |
 
## Getting started
 
### Prerequisites
 
- Docker
- A Kubernetes cluster (kind, kubeadm or Docker Desktop)
- `kubectl`
- Python 3.10+ (only for running the tests)
- The `solc` 0.8.18 binary, downloaded from the [Solidity releases](https://github.com/argotorg/solidity/releases/download/v0.8.18/solc-static-linux), placed in `director/` and renamed to `solc-v0.8.18`. It is copied into the image so the director service can compile the contract offline.
 
### Run on Kubernetes
 
```sh
# 1. Build the images
docker build -t auth-service:latest ./auth
docker build -t employee-service:latest ./employee
docker build -t director-service:latest ./director
 
# 2. Deploy everything
kubectl apply -f ./k8s/
```
 
Useful commands:
 
```sh
kubectl get pods
kubectl logs deployment/auth-service
kubectl rollout restart deployment/director-service
kubectl port-forward svc/ganache-cli 8545:8545
```
 
### Run with Docker Compose
 
`docker-compose.yaml` starts PostgreSQL, MongoDB, Redis and the three services. It does not include Ganache, so the blockchain voting flow (`/decision`) needs the Kubernetes setup.
 
```sh
docker compose up --build
```
 
## Configuration
 
Services read their settings from environment variables (see `k8s/config.yaml` and `k8s/secret.yaml`).
 
| Variable | Used by | Description |
|---|---|---|
| `DATABASE_URL` | auth | SQLAlchemy connection string |
| `JWT_SECRET_KEY` | all | Shared secret for signing and verifying JWTs |
| `MONGO_HOST`, `MONGO_PORT`, `MONGO_USERNAME`, `MONGO_PASSWORD`, `MONGO_DB` | employee, director | MongoDB connection |
| `REDIS_HOST`, `REDIS_PORT` | employee, director | Redis connection |
| `GANACHE_URL` | director | Ethereum node URL |
 
> The values in this repository are for local development only. Replace all secrets before any real deployment.
 
## Testing
 
A pytest-based grader is included in `iep_grader/`.
 
```sh
cd iep_grader
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-pytest.txt
 
kubectl port-forward svc/ganache-cli 8545:8545
 
pytest -q --type all \
  --authentication-url http://127.0.0.1:5000 \
  --jwt-secret <your-jwt-secret> \
  --roles-field role --employee-role employee --director-role director \
  --with-authentication \
  --employee-url http://127.0.0.1:5001 \
  --director-url http://127.0.0.1:5002 \
  --with-blockchain --provider-url http://127.0.0.1:8545 \
  --grade-report-file grade_report.json
```
 
## Project structure
 
```
.
├── auth/            # Authentication service (Flask, PostgreSQL)
├── employee/        # Employee service (Flask, MongoDB, Redis)
├── director/        # Director service, voting contract and blockchain poller
│   └── contracts/voting.sol
├── redis_logger/    # Optional Redis debug pod
├── k8s/             # Kubernetes manifests
├── iep_grader/      # Pytest grader for all services
└── docker-compose.yaml
```
 
## Notes
 
- Email validation in the auth service runs offline (no deliverability check) and accepts only `.com` domains, so the project works without internet access.
- The `director` service exposes extra helper endpoints (`/seed`, `/most_profitable_asset`, `/highest_roi_asset`) that are meant for testing and should be removed or protected in production.
 
