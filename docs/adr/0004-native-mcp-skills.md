---
status: accepted
supersedes: ADR-0001
---

# Serve Skills Natively via the MCP Skills Extension

Skills are served through the MCP Skills extension (SEP-2640), using FastMCP 4.2's `fastmcp.skills.provider.SkillsDirectoryProvider`. Each endpoint serves all of its category's skills, both user-invoked and model-invoked, through that single provider. The `@prompt` wrappers and hand-written `data://` resources for supporting files that ADR-0001 introduced are removed.

ADR-0001 was a workaround: clients had no way to invoke server-provided skills the way they invoke local skills, so user-invoked skills were also exposed as prompts. The Skills extension closes that gap, which removes the reason for serving everything twice. The resource-only providers that ADR-0001 relied on are deprecated in FastMCP 4.2 and removed in 4.3, so staying on them was not an option long-term.

## Consequences

- Clients that do not support the Skills extension lose slash-command access to user-invoked skills. We accept this; we do not keep fallback prompt wrappers.
- Skills are no longer installed locally on clients. The skills mode of `sync.sh` and the `/buc-skills` endpoint that existed only to feed it are removed, which makes ADR-0003 obsolete. `sync.sh` keeps its MCP-config and model modes, which already fetch over HTTP.
- The new provider refuses to start if a skill folder is invalid against the Agent Skills spec. A skill's folder name must equal its `name:`. That is why the **Skill Source** moved from a folder-name prefix (`mattpocock_grill-me`) to its own directory layer (`mattpocock/grill-me`). Skill URIs changed accordingly.
