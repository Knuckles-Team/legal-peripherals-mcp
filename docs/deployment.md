# Deployment

<!-- BEGIN GENERATED: deployment-options -->
## Deployment Options

`legal-peripherals-mcp` supports local stdio, a loopback-only development listener, a
least-privilege stdio container, and a remote authenticated HTTPS boundary.
Provider endpoint, credential, selector, identity, and trust material are supplied
at runtime through `AgentConfig`; none is stored in this repository.

### Installed stdio process

```json
{
  "mcpServers": {
    "legal-peripherals": {
      "command": "legal-peripherals-mcp",
      "args": [],
      "env": {"MCP_TOOL_MODE": "intent"}
    }
  }
}
```

### Loopback development listener

```bash
legal-peripherals-mcp --transport streamable-http --host 127.0.0.1 --port 8000
```

Do not expose this listener beyond loopback. Network deployments require direct TLS
or an explicitly trusted TLS-terminating ingress, configured authentication, exact
`MCP_ALLOWED_HOSTS`, and an exact trusted-proxy CIDR policy.

### Least-privilege local container

```bash
docker run -i --rm \
  --read-only \
  --cap-drop=ALL \
  --security-opt=no-new-privileges \
  --pids-limit=256 \
  --tmpfs /tmp:rw,noexec,nosuid,nodev,size=64m \
  -e TRANSPORT=stdio \
  registry.example.invalid/legal-peripherals-mcp@sha256:<digest> legal-peripherals-mcp
```

The operator projects the selected AgentConfig profile into the process at runtime;
the image remains immutable and contains no environment connection profile.

### Remote authenticated HTTPS endpoint

```json
{
  "mcpServers": {
    "legal-peripherals": {"url": "https://service.example.invalid/mcp"}
  }
}
```

Store the real remote URL, outbound identity reference, and TLS-profile reference in
`AgentConfig`, not in MCP client JSON or documentation.
<!-- END GENERATED: deployment-options -->

This page covers running `legal-peripherals-mcp` as a long-lived server: the
Caddy reverse proxy, and giving it a DNS name with Technitium.

> `legal-peripherals-mcp` ships an **MCP server** (console script
> script `legal-peripherals-agent`). The MCP server is a typed, deterministic tool
> conversational use.

## Run the MCP server

The transport is selected with `--transport` (or the `TRANSPORT` env var):

=== "stdio (default)"

    ```bash
    legal-peripherals-mcp
    ```
    For IDE / desktop MCP clients that launch the server as a subprocess.

=== "streamable-http"

    ```bash
    legal-peripherals-mcp --transport streamable-http --host 0.0.0.0 --port 8000
    ```
    A network server with a `/health` endpoint and `/mcp` route.

=== "sse"

    ```bash
    legal-peripherals-mcp --transport sse --host 0.0.0.0 --port 8000
    ```

Health check (HTTP transports):

```bash
curl -s http://localhost:8000/health        # {"status":"OK"}
```

## Configuration (environment)

`legal-peripherals-mcp` is configured entirely from the environment. The **required**
set:

| Var | Default | Meaning |
|---|---|---|
| `SOSTOOL` | `True` | Register the `legal_sos_entity_lookup` tool |
| `EINTOOL` | `True` | Register the `legal_draft_ein_form` tool |
| `STATUTETOOL` | `True` | Register the `legal_lookup_statute_rules` tool |
| `BYPASS_IRS_FILING_HOURS` | `False` | Bypass the IRS active-hours restriction (development only) |
| `OPENCORPORATES_API_TOKEN` | _(empty)_ | OpenCorporates token for `legal_sos_entity_lookup`; without it lookups report that no source is configured |
| `OPENCORPORATES_BASE_URL` | `https://api.opencorporates.com/v0.4` | OpenCorporates API base, overridable for a proxy or self-hosted mirror |
| `SOS_TIMEOUT_SECONDS` | `30` | Time limit for a Secretary of State lookup |
| `EIN_TIMEOUT_SECONDS` | `30` | Time limit for an EIN draft |
| `STATUTE_TIMEOUT_SECONDS` | `30` | Time limit for a statute lookup |
| `LEGAL_KG_INGEST` | `true` | Ingest looked-up entities and drafted EIN applications into the knowledge graph; set `false` to disable |
| `LEGAL_PERIPHERALS_BASE_URL` | `http://localhost:8000` | Base URL of the backing legal-peripherals API |
| `LEGAL_PERIPHERALS_TOKEN` | _(empty)_ | Bearer credential for the backing API |
| `TLS_PROFILE` / `TLS_PROFILE_REF` | _(system trust)_ | AgentConfig transport profile; verification remains mandatory |

Plus `HOST` / `PORT` / `TRANSPORT` for HTTP transports. Copy
[`.env.example`](https://github.com/Knuckles-Team/legal-peripherals-mcp/blob/main/.env.example)
to `.env` and populate only what the operator use; the connector remains inactive against the
backing API when `LEGAL_PERIPHERALS_TOKEN` is absent.

## Docker Compose

The repo ships [`docker/compose.yml`](https://github.com/Knuckles-Team/legal-peripherals-mcp/blob/main/docker/compose.yml).
It publishes the HTTP server on `:8000`:

```yaml
services:
  legal-peripherals-mcp:
    image: example/legal-peripherals-mcp@sha256:<digest>
    container_name: legal-peripherals-mcp
    hostname: legal-peripherals-mcp
    restart: always
    environment:
      - PYTHONUNBUFFERED=1
      - TRANSPORT=streamable-http
      - HOST=0.0.0.0
      - PORT=8000
      - SOSTOOL=True
      - EINTOOL=True
      - STATUTETOOL=True
    ports:
      - "8000:8000"
    healthcheck:
      test: ["CMD", "python3", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
```

```bash
cp .env.example .env          # then edit the LEGAL_PERIPHERALS_* values
docker compose -f docker/compose.yml up -d
docker compose -f docker/compose.yml logs -f
```

## Behind a Caddy reverse proxy

Expose the HTTP server on a hostname with automatic TLS. Add to the operator's `Caddyfile`:

```caddy
# Internal (self-signed) — homelab .example.invalid zone
legal-peripherals-mcp.example.invalid {
    tls internal
    reverse_proxy legal-peripherals-mcp:8000
}
```

```caddy
# Public — automatic Let's Encrypt
legal-peripherals-mcp.example.com {
    reverse_proxy legal-peripherals-mcp:8000
}
```

Reload Caddy:

```bash
docker compose -f services/caddy/compose.yml exec caddy caddy reload --config /etc/caddy/Caddyfile
```

## DNS with Technitium

Point the hostname at the host running Caddy. Via the Technitium API:

```bash
curl -s "http://technitium.example.invalid:5380/api/zones/records/add" \
  --data-urlencode "token=$TECHNITIUM_DNS_TOKEN" \
  --data-urlencode "domain=legal-peripherals-mcp.example.invalid" \
  --data-urlencode "zone=arpa" \
  --data-urlencode "type=A" \
  --data-urlencode "ipAddress=192.0.2.10" \
  --data-urlencode "ttl=3600"
```

…or add an **A record** `legal-peripherals-mcp.example.invalid → <caddy-host-ip>` in the
Technitium web console (`http://technitium.example.invalid:5380`). The ecosystem
[`technitium-dns-mcp`](https://knuckles-team.github.io/technitium-dns-mcp/) automates
this as a tool.

## Register with an MCP client

Add to the operator's client's `mcp_config.json`:

```json
{
  "mcpServers": {
    "legal_peripherals_mcp": {
      "command": "uv",
      "args": ["run", "legal-peripherals-mcp"],
      "env": {
        "SOSTOOL": "True",
        "EINTOOL": "True",
        "STATUTETOOL": "True"
      }
    }
  }
}
```

For a remote HTTP server, point the client at `http://legal-peripherals-mcp.example.invalid/mcp`
instead.
