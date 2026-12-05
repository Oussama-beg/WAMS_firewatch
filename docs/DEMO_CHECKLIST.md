# WAMS 2026 Live Demonstration Checklist

Use a clean WAMS environment. Do not stop, recreate or remove the GP FireWatch stack.

1. Show the architecture and identify each microservice and its own database.
2. Open the Django Template UI through Traefik.
3. Register a normal user and log in; show the returned token in the browser/network/API client.
4. Show that an authenticated profile endpoint works and an unauthenticated protected endpoint is rejected.
5. Create a fire report and demonstrate list/detail/update/delete CRUD operations.
6. Upload report media and show the media service response.
7. Submit a report with coordinates and demonstrate geolocation/nearby matching.
8. Open RabbitMQ at `http://localhost:15673/` and show the durable `notifications.report-created` queue (or use `docker compose -p wamsfirewatch exec rabbitmq rabbitmqctl list_queues name messages consumers`).
9. Create another report; show the `report.created` event being consumed by `notification-worker` and the resulting notification.
10. Open Consul and show service registrations with passing health checks.
11. Open Traefik dashboard and show API/Django UI routers and backend services.
12. Show the distinct server terminals/hostnames/IP addresses for the actual multi-server deployment.
13. Show test results and explain any known limitations honestly.

**Do not claim** the local single-machine Compose network is multi-physical-server deployment. It is a rehearsal/simulation only.
