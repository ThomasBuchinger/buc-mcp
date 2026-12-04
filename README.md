# BUC-MCP

This is my collection of skills/tools related to AI agents.

AI Agents rely a lot on local client configuration. While most features are supported by most Agent-Harnesses they all assume stuff to be in different directories. This project aims be a Toolbox for AI Agent configuration:

- **Centralize Skills**: Collect Skills in a central place and serve them over the MCP Skills extension (SEP-2640)
- **Categorize**: Keep the Agent context focused, by providing use-case specific collection of Tools
- **Configuration Mangement**: sync models and MCP server configuration

| MCP Endpoint          | Description |
|-----------------------|-------------|
| `/buc-coding/mcp`     | Skills for writing feature-specs |
| `/buc-kubernetes/mcp` | Skills for troubleshooting and handling Kubernetes Manifests (DevOps focused) |
| `/buc-context7/mcp`   | proxy to `https://mcp.context7.com/mcp`, because envoy has problems with their HTTPS-Cert |

Skills require a client that supports the MCP Skills extension. Clients without it see the
skill files as `skill://` resources, but cannot invoke a skill by name.

## Skills

Skills live at `skills/<category>/<source>/<skill>/SKILL.md`:

## Configuration Management

This MCP server provides a script to update agent client configuration:

* **MCP Server**: Update the MCP server configuration (currently only Opencode)
* **Models**: sync available models for agent that don's support discovery

```shell
curl https://buc-mcp.10.0.0.190.nip.io/sync.sh | bash
```

### Recommended skills

```shell
devbox add skills
skills add vercel-labs/skills --skill find-skills --project --yes
skills add https://github.com/thomasbuchinger 

# Coding
skills add obra/superpowers
skills add mattpocock/skills

# Kubernetes
skills ...
```



## Architecture

```
                    ┌─────────────────────────────┐
                    │  FastAPI Parent App         │
                    │                             │
  Client ──────────►│  /buc-coding/mcp ───────────┼──► FastMCP "buc-coding"
  picks endpoint    │     (skills/coding)         │
  (coding/k8s/ctx)  │                             │
                    │  /buc-kubernetes/mcp ───────┼──► FastMCP "buc-kubernetes"
                    │     (skills/kubernetes)     │
                    │                             │
                    │  /buc-context7/mcp ─────────┼──► FastMCP "buc-context7"
                    │     │                       │
                    │     └──► ProxyClient ───────┼──► mcp.context7.com
                    │                             │
                    │  /health/live               │
                    │  /health/ready              │
                    │  /health/context7/ready     │
                    │  /metrics                   │
                    └─────────────────────────────┘
```

### Kubernetes Deployment

Deploy the MCP server via Kustomize. You will need to set the Container image to the correct release

```yaml
resources:
- https://github.com/thomasbuchinger/buc-mcp/k8s?timeout=120&ref=main
- buc-mcp.yaml

images:
- name:  ghcr.io/thomasbuchinger/buc-mcp
  newTag: v0.5.0
```

To use the Context7 Proxy, you need to inject the `CONTEXT7_API_KEY` Environment variable in you kustomize Deployment.

```yaml
# kustomization.yaml
patches:
  - patch: |-
      apiVersion: apps/v1
      kind: Deployment
      metadata:
        name: buc-mcp
      spec:
        template:
          spec:
            containers:
              - name: buc-mcp
                env:
                  - name: CONTEXT7_API_KEY
                    valueFrom:
                      secretKeyRef:
                        name: buc-mcp-secrets
                        key: context7
```

```bash
# Secret template
kubectl create secret generic buc-mcp-secrets --from-literal=context7=YOUR_KEY --dry-run client -o yaml
```