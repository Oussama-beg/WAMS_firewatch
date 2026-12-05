# WAMS 2026 Live Demonstration Checklist

Start vm-a first (infrastructure, then the services), then vm-b. Application address: `http://192.168.56.11:18080/`.

1. Show the architecture and name each microservice and its own database.
2. Show both servers: `hostname` and `hostname -I` on vm-a (192.168.56.11) and vm-b (192.168.56.12), then `docker ps` on each.
3. Open the web UI through Traefik, register a normal user and log in.
4. Show that a protected endpoint without a token is rejected (HTTP 401).
5. Show that a regular user is refused on the administrator endpoint (HTTP 403).
6. Create a fire report and demonstrate list, detail, update and delete; upload an image with a report.
7. Submit a report with coordinates and show the nearby matching.
8. Open RabbitMQ (`http://192.168.56.11:15673/`) and show the durable `notifications.report-created` queue and its consumer.
9. Create another report near a user with alerts enabled; show the notification in that user's account.
10. Open Consul (`:18500`) and show every service registered with passing health checks; `wams-report` shows two instances on two servers.
11. Open the Traefik dashboard (`:18081`): the public routers, the internal `/svc/<service>` routers, and `wams-report` with two servers.
12. Failover: on vm-a run `./wams.sh report down 2`; show that Consul lists one `wams-report` instance and the application still works; start it again with `./wams.sh report up 2`.
