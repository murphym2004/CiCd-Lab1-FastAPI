# CICD-2 

---

##Lab 8
![alt text](image.png)

![alt text](image-1.png)

![alt text](image-2.png)

![alt text](image-3.png)

![alt text](image-4.png)

Competing consumers and fanout. In Lab 7, two workers shared one queue, so one worker received each delivery. In Lab 8, publishing one event put a copy in lab8.notify and another in lab8.analytics. Both queues showed Ready = 1.
Stopping Analytics. While Analytics was stopped, its copy could wait in its own queue while Notification continued processing independently. When I restarted Analytics, it printed order 203, and its Ready count returned to 0.
Topic patterns. order.* matches exactly one word after order. order.# matches zero or more. For example, my audit listener received order.created.online through order.#; that key falls outside the order.* pattern.
Reusing the listener. The command-line argument selects the queue. RabbitMQ applies the bindings before delivery, so I could use the same event_listener.py for Orders, Payments, and Audit.
Poison messages. A poison message repeatedly fails processing, for example when a consumer expects JSON and receives malformed data. To retain a rejected message for inspection, the queue needs a configured dead-letter exchange and a route to a dead-letter queue.

Producer, queue, and consumer. The FastAPI /orders endpoint is the producer. It publishes each order to RabbitMQ. orders_queue holds orders until a consumer, worker.py, receives them for processing.

Why Ready increased. While the worker was stopped, FastAPI could still publish orders. Each accepted order stayed in the queue, so the Ready count increased.

What changed during processing. When the worker received an order, its status changed from Ready to Unacknowledged. After the 12-second delay, the worker acknowledged it and RabbitMQ removed it from the queue.

What HTTP 202 means. A 202 Accepted response tells the client the API queued the order. The worker may still be offline or busy when the client receives that response.

Why the endpoint uses await. While one request waits for RabbitMQ to confirm publication, FastAPI can make progress on other requests.

Prefetch set to 2. I saw [highest Unacknowledged count you observed] with one worker. RabbitMQ could deliver up to two orders before receiving an acknowledgement, but the worker still finished processing each order before starting the next.

Two competing consumers. With both workers running, I saw [Consumers count] consumers and up to [highest Unacknowledged count you observed] unacknowledged orders. With prefetch set to 1, each worker could hold one order at a time.

Stopping a worker mid-order. I interrupted Worker A while it was processing order [ID]. Worker B [received that same ID / did not show that ID during my test]. If a connection closes while a delivery is still unacknowledged, RabbitMQ can requeue it, so another worker may receive the same order.

What the event loop does. When a coroutine pauses at await for a network operation, the event loop runs other work that is ready. It resumes the waiting coroutine when the result is available.

## Running the services

Run these commands in two separate Codespaces terminals.

Terminal 1 – Product Service (port 8001):
python -m uvicorn product_service.main:app --host 0.0.0.0 --port 8001 --reload

Terminal 2 – User API (port 8000):
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Use the Codespaces Ports tab to open port 8000, then add /docs to the URL to test the User API.

## Product endpoint
GET /api/products/{product_id} retrieves a product through the User API.
For example, /api/products/1 returns:

{"id": 1, "name": "Laptop", "price": 899.0}

A missing product returns 404. If the Product Service is unavailable, the User API returns 503.
Configuration
PRODUCT_SERVICE_URL sets the address the User API uses to contact the Product Service. It defaults to http://127.0.0.1:8001 in Codespaces.
For separate Docker containers in a future lab, it can be set to http://product-service:8001 without changing the application code.

## Testing
Run:
python -m pytest

## Lab5 structure

app/   # Existing User API
├── __init__.py
├── main.py   
├── database.py   
├── models.py  
├── schemas.py   
└── product_client.py  

product_service/  
├── __init__.py
└── main.py

tests/
├── conftest.py  
├── test_users.py   
└── test_remote_products.py  

---

project-name/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   ├── services.py
│   └── models.py
│   
├── tests/
│   ├── __init__.py
│   └── test_main.py
│
├── requirements.txt
├── README.md
└── .gitignore

---
```
