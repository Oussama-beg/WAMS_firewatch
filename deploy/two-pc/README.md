# Two-PC deployment (Fedora + Windows)
> Alternative layout. The deployment validated for this project is `deploy/portable`.

PC A (Fedora): PostgreSQL, RabbitMQ, Consul server, Traefik, Django UI, Auth Service, API Gateway.
PC B (Windows, Docker Desktop): Report, Geolocation, Media, Notification Service + worker.

Consul runs as one server on PC A. Services on both PCs are registered in its catalog with their
real LAN address and an HTTP health check; Traefik reads that catalog.

Order: same repo and identical deploy/two-pc/.env on both PCs; PC A: ./render-consul.sh then
`docker compose -f pc-a/docker-compose.yml --env-file .env up -d --build`; PC B:
`docker compose -f pc-b/docker-compose.yml --env-file .env up -d --build`; open http://PCA_IP:18080
