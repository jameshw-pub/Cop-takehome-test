# Private Network Deployment

This deployment keeps the weather app off the public internet. Docker Compose starts two services:

- `app`: the weather application, listening only on the private Docker network at `172.28.10.10:8000`
- `wireguard`: the VPN endpoint, publishing only UDP `51820`

## Start

From the repository root:

```sh
cp .env.example .env
docker compose -f deploy/docker-compose.yml up -d --build
```

The app has no public HTTP port mapping. Access it from a WireGuard client at:

```text
http://172.28.10.10:8000
```

## VPN Client Configuration

The WireGuard container generates a peer configuration after startup:

```sh
deploy/wireguard/generated/peer1/peer1.conf
```

Use that generated file as the client profile. `deploy/wireguard/client.conf.example` shows the expected shape when configuring a client manually.

## Verify Access Control

From outside the VPN, the HTTP port is not published:

```sh
curl --connect-timeout 3 http://127.0.0.1:8000/healthz
```

Expected result: connection refused or timeout.

After connecting to WireGuard:

```sh
curl http://172.28.10.10:8000/healthz
```

Expected result:

```json
{"status":"ok"}
```

This confirms the application is reachable through the VPN path and not reachable through a public HTTP port.

