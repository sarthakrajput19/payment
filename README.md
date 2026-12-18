# 💳 PaySecure: Payment Service

**Live demo:** [paysecure-sarthak.streamlit.app](https://paysecure-sarthak.streamlit.app) (demo mode, test cards only)

A Spring Boot payment REST API backed by MongoDB, containerized with Docker, with a Streamlit dashboard (`payment-gui/`) for cards, OTP-verified payments, top-ups, refunds, cancellations and a rule-based fraud check. Jenkins, SonarQube and Prometheus/Grafana files cover CI, code quality and monitoring.

## Architecture

| Part | Tech | Where |
| --- | --- | --- |
| Payment API | Java, Spring Boot, port 8088, base path `/payment` | `src/` |
| Database | MongoDB | `docker-compose.yml`, `docker-compose-mongo.yml` |
| Dashboard | Streamlit | `payment-gui/` |
| CI and quality | Jenkins, SonarQube | `Jenkinsfile`, `sonar/` |
| Monitoring | Prometheus, Grafana | `Monitoring/` |

Main endpoints: `GET /status`, `POST /addcard`, `GET /allcards`, `POST /initiate`, `POST /verify`, `PUT /topupcard`, `GET /history/{cardNumber}`, `POST /refund`, `POST /cancel/{transactionId}`, `GET /fraud-check/{transactionId}`. A Postman collection is in `payment.postman_collection.json`.

## Dashboard modes

| Mode | When | Behaviour |
| --- | --- | --- |
| Live | `PAYMENT_API_URL` is set and answers | Calls the Spring Boot service |
| Demo | `PAYMENT_API_URL` unset or unreachable | In-memory copy of the service rules (`payment-gui/backends.py`), generated test cards, CVV `123`, OTP shown as a simulated SMS |

## Run with Docker

```bash
docker network create payment-network
docker compose up -d            # MongoDB, payment-service, payment-gui
# Dashboard: http://localhost:8501   API: http://localhost:8088/payment/status
```

## Run the dashboard alone (demo mode)

```bash
pip install -r payment-gui/requirements.txt
streamlit run payment-gui/app.py
```

## Deploy the dashboard on Streamlit Community Cloud

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
2. **Create app** → repository `sarthakrajput19/payment`, branch `main`, main file `payment-gui/app.py`.
3. Leave `PAYMENT_API_URL` unset to run in demo mode, or set it in **Secrets** to a deployed payment API.

Detailed build and run notes: [`ReadMe-payment.md`](ReadMe-payment.md).
