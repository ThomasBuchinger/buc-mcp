# PRD: Serve Skills Natively via the MCP Skills Extension

## Problem Statement

BUC-MCP serves **Skills** through a set of workarounds that existed because MCP clients could not treat server-provided skills like local ones:

- User-invoked skills are wrapped as MCP prompts so they can be called as slash commands, and their supporting files are re-exposed by hand as `data://` resources. Every new user-invoked skill needs hand-written glue code (ADR-0001).
- Resources are additionally exposed as tools (`ResourcesAsTools`) for clients without resource support.
- Skills are split into `coding` and `coding-passive` folders only to decide *how* the server wraps them, not because the distinction means anything to the agent.
- A dedicated `/buc-skills` endpoint and a skills mode in `sync.sh` copy skills into each project's local skills directory, where they go stale (ADR-0003).

FastMCP 4.2 implements the MCP Skills extension (SEP-2640), which lets clients discover and load skills from the server directly. The resource-only skills providers the server uses today are deprecated in FastMCP 4.2 and removed in 4.3. The new provider refuses to start unless every skill folder name equals its `name:`. Today 11 of 12 skills violate that rule, and two skills share the name `grill-to-prd`.

## Solution

Each skill endpoint (`/buc-coding`, `/buc-kubernetes`) serves all skills of its **Skill Category** through the native MCP Skills extension, using a single skills provider per endpoint. All workarounds are removed: prompt wrappers, hand-written supporting-file resources, `ResourcesAsTools`, the `prompts/` tree, the `/buc-skills` endpoint and the skills mode of `sync.sh`.

The skill tree is reorganised to `skills/<category>/<source>/<skill>/`. The **Skill Source** (the upstream author or collection) becomes its own directory layer instead of a folder-name prefix, so folder names can equal skill names. Skill names are unique across the repo. Skills refer to each other by bare name and to their own files by relative path. A repo-rules test enforces the layout and the uniqueness, because FastMCP does not.

Decisions are recorded in ADR-0004, which supersedes ADR-0001 and deprecates ADR-0003. Terms are defined in `.agents/CONTEXT.md`.

## User Stories

1. As an engineer, I want my agent to discover all coding skills from `/buc-coding` through the MCP Skills extension, so that I don't have to install anything locally.
2. As an engineer, I want my agent to discover all kubernetes skills from `/buc-kubernetes` through the MCP Skills extension, so that kubernetes skills are available without local setup.
3. As an engineer, I want to invoke a server-provided skill such as `grill-me` the same way I invoke a local skill, so that I don't need to know whether it is local or remote.
4. As an agent, I want each skill's supporting files (e.g. `resources/ADR-FORMAT.md` for `grill-me`) delivered with the skill, so that relative references inside the skill text resolve.
5. As an agent, I want skills that used to be "passive" and skills that used to be "active" served the same way, so that I can pick up any of them by description or have the user invoke any of them by name.
6. As an agent, I want every skill name on an endpoint to be unique, so that a reference like `/swe-prd-next` is never ambiguous.
7. As an agent following the `swe-prd-*` workflow, I want each skill's hand-off instructions to name skills that actually exist (`/swe-prd-next`, `/swe-prd-start`, `/swe-prd-update-decisions`), so that the workflow does not dead-end on a misspelled or nonexistent skill.
8. As an agent using `grill-me`, I want the skill to point to `resources/CONTEXT-FORMAT.md` for glossary updates and `resources/ADR-FORMAT.md` for ADRs, so that I use the correct format for each.
9. As a maintainer, I want to add a new skill by dropping a folder at `skills/<category>/<source>/<skill>/`, so that no Python glue code is needed.
10. As a maintainer, I want the Skill Source visible in the directory path, so that I can see at a glance which upstream author a skill comes from.
11. As a maintainer, I want a skill's name to stay the short upstream name (e.g. `grill-me`, not `mattpocock-grill-me`), so that agents and users see the names the authors chose.
12. As a maintainer, I want my adapted version of an upstream skill to have a distinct name (`buc-grill-to-prd` vs `to-prd`), so that both can coexist without collisions.
13. As a maintainer, I want the server to refuse to start if a skill folder is invalid against the Agent Skills spec, so that a broken skill never silently goes missing in production.
14. As a maintainer, I want a test to fail if a `SKILL.md` is not exactly at `skills/<category>/<source>/<skill>/`, so that a skill without a Skill Source layer is caught before merge.
15. As a maintainer, I want a test to fail if two skills anywhere in the repo share a `name:`, so that collisions across Skill Sources and across Skill Categories are caught, which FastMCP cannot detect.
16. As a maintainer, I want a per-endpoint test asserting a hardcoded minimum set of skills, so that I know each endpoint is wired to the right category without re-testing FastMCP's discovery.
17. As a maintainer, I want a test that reads one supporting file through an endpoint, so that I know supporting files are wired correctly.
18. As a maintainer, I want the codebase free of prompt wrappers, hand-written resources and `ResourcesAsTools`, so that there is one way to serve a skill.
19. As a maintainer, I want the `coding-passive` and `kubernetes-passive` folders gone, so that the repo has no distinction that has no effect.
20. As a maintainer, I want `kubernetes-yaml` under the `buc` Skill Source, so that every skill follows the same layout.
21. As an operator, I want the readiness probe to keep checking only that each FastMCP server responds, so that it does not depend on which skills or prompts exist.
22. As an operator, I want the `/buc-skills` endpoint removed from the server, the health routes and the landing page, so that nothing references an endpoint that no longer exists.
23. As an operator, I want every endpoint that serves skills to still expose at least one tool, so that clients that misbehave with tool-less servers keep working.
24. As an engineer, I want `sync.sh` to keep syncing MCP configs and models, so that only the obsolete skills mode disappears.
25. As an engineer, I want `sync.sh` to no longer offer a skills mode, so that I'm not tempted to create stale local copies.
26. As a visitor of the landing page, I want the skills section to list all skills under the new three-level layout, so that the page matches what the endpoints serve.
27. As a reader of the docs, I want the product spec, README and landing-page sync text to describe native skill serving, so that the documentation matches the system.
28. As a future maintainer, I want ADR-0004 to explain why the prompt-wrapper workaround was removed, so that nobody re-adds it without knowing the history.
29. As the only consumer, I want the release marked as breaking, so that the changelog makes clear that skill URIs and some names changed and locally synced skills must be deleted by hand.

## Implementation Decisions

- **Precondition:** FastMCP is already upgraded to 4.2 (and the MCP SDK to 2.x) in a separate change by the developer. This PRD assumes that state.
- **Provider:** each skill endpoint registers exactly one native skills directory provider (from FastMCP's `skills.provider` module) with a single root, the Skill Category folder. The provider registers the Skills extension automatically and keeps serving `skill://` resources as well. Skills are read once at startup (no reload).
- **Endpoints:** `buc-coding` serves `skills/coding/`, `buc-kubernetes` serves `skills/kubernetes/`. `buc-skills` is removed entirely: server instance, ASGI mount, lifespan entry, health-route parameter, landing-page known-server list and README row.
- **Removed workarounds:** all `@prompt` skill wrappers, the hand-written `data://` supporting-file resources, the `prompts/` directory with both filesystem prompt providers, the `ResourcesAsTools` transform on `buc-coding`, and the now-unused skill frontmatter helpers if nothing else uses them.
- **Noop tool kept:** the existing noop tool stays on `buc-kubernetes` and is added to `buc-coding`, which would otherwise have no tools. Removing it is a separate concern.
- **Skill tree:** the path is `skills/<category>/<source>/<skill>/SKILL.md`. Leaf folder equals `name:`. The final tree:
  - `coding/dotai/`: `swe-prd-create`, `swe-prd-next`, `swe-prd-start`, `swe-prd-update-decisions` (names unchanged)
  - `coding/mattpocock/`: `grill-me`, `tdd`, `to-prd` (renamed from `grill-to-prd`), `prd-to-plan` (renamed from `prd-to-plans`)
  - `coding/awsomeskills/`: `test-driven-development`
  - `coding/anthropic/`: `frontend-design`
  - `coding/buc/`: `buc-grill-to-prd` (renamed from `grill-to-prd`)
  - `kubernetes/buc/`: `kubernetes-yaml`
- **Naming rules:** skill names are unique across the whole repo, not just per endpoint, because agents install and invoke skills by name. An adapted copy of an upstream skill gets a distinct name.
- **Reference rules in skill text:** other skills are referenced by bare name with a leading slash; own supporting files by a path relative to the skill folder. Concrete fixes:
  - `/swe-prd-update-decsions` → `/swe-prd-update-decisions`
  - `/prd-start` → `/swe-prd-start`
  - `/prd-update-progress` (nonexistent) → `/swe-prd-update-decisions`
  - In `grill-me`, both `@skill:matpocock-grillme/...` references become relative paths: the glossary reference to `resources/CONTEXT-FORMAT.md`, the ADR reference to `resources/ADR-FORMAT.md` (it pointed to the wrong file).
- **Readiness:** logic unchanged. It only proves each FastMCP server responds and deliberately does not check for specific skills or prompts.
- **Landing page:** only the discovery glob changes, from two to three directory levels (category / source / skill). Skill lookup by name keeps working because names are unique. The page does not read from the provider.
- **sync.sh:** the skills mode and all MCP-session helpers used only by it (session init, MCP post, resource listing and reading, skill selection) are removed. MCP-config and model modes are untouched. No cleanup mode for previously synced local skills.
- **skills-lock.json:** the `tdd` entry's path is updated to the new location.
- **Release:** a breaking-change commit (`feat!:` / `BREAKING CHANGE:`) so semantic-release records that skill URIs, some skill names and the `/buc-skills` endpoint changed.
- **Documentation:** ADR-0004 (accepted), ADR-0001 marked superseded, ADR-0003 marked deprecated, `.agents/CONTEXT.md` created (already done during the grilling session). Product spec content model, component table and endpoint list are updated; the landing-page sync text no longer mentions skills.

## Public Interface

**MCP endpoints**

| Endpoint | Serves | Change |
|---|---|---|
| `/buc-coding/mcp` | all skills under `skills/coding/` via the Skills extension (`skills/list`, `skills/get`) and `skill://` resources; one noop tool | prompts removed, `list_resources`/`read_resource` tools removed, noop tool added |
| `/buc-kubernetes/mcp` | all skills under `skills/kubernetes/`, same mechanisms; one noop tool | prompts removed |
| `/buc-skills/mcp` | — | **removed** |
| `/buc-context7/mcp`, `/buc-personal/mcp` | unchanged | — |

**Skill URI contract (breaking change)**

- Before: `skill://<source>_<skill>/SKILL.md` (e.g. `skill://mattpocock_grill-me/SKILL.md`)
- After: `skill://<source>/<skill>/SKILL.md` (e.g. `skill://mattpocock/grill-me/SKILL.md`); supporting files at `skill://<source>/<skill>/<relative path>`

**Prompts (breaking change)**

- Removed: `grill_me`, `tdd`, `grill_me_to_prd`, `frontenddesign`, `kubernetes_yaml`, and resources `data://mattpocock_grill-me/resources/ARD-FORMAT.md`, `data://mattpocock_grill-me/resources/CONTEXT-FORMAT.md`, `data://frontend-design/SKILL.md`.

**Skill folder schema (breaking change)**

```
skills/<category>/<source>/<skill>/SKILL.md      # <skill> == frontmatter name, unique repo-wide
skills/<category>/<source>/<skill>/<supporting files>
```

**Python**

```python
def register_health_routes(app, coding, kubernetes, context7=None, kanban=None): ...   # syncSkill parameter removed
```

Module-level server objects `coding`, `kubernetes`, `context7`, `mcp_personal` stay; `syncSkill` and `syncSkill_app` are removed.

**sync.sh**

- Modes: MCP configs, models. The skills mode is removed.

## Testing Decisions

- **Principle:** test our wiring and our rules, not FastMCP. Skill discovery, frontmatter validation and the extension protocol belong to FastMCP and are not re-tested.
- **Repo-rules test (new, no server):** every `SKILL.md` under `skills/` sits exactly at `<category>/<source>/<skill>/`, and every frontmatter `name:` is unique across the whole repo. These are the two rules FastMCP does not enforce.
- **Endpoint wiring tests (rewritten):** for `buc-coding` and `buc-kubernetes`, list skills through an in-memory FastMCP client and assert that a **hardcoded** minimum set of names is present (e.g. `grill-me`, `frontend-design` on coding; `kubernetes-yaml` on kubernetes). Comparing against the filesystem was rejected because it would test FastMCP's discovery rather than our wiring. Read one supporting file (`grill-me`'s `resources/CONTEXT-FORMAT.md`) to prove supporting files are wired.
- **No e2e test for the extension:** testing `skills/list` and `skills/get` over HTTP would test external code.
- **Landing page test (updated):** the skills section lists skills under the three-level layout.
- **Removed tests:** prompt-listing and prompt-extendability tests for coding and kubernetes, all tests against `buc-skills` (unit and e2e), and the skills-mode bats tests for `sync.sh`.
- **Health tests:** adjusted to the new health-route signature; readiness behaviour itself is unchanged.
- **Prior art:** the current per-server tests use an in-memory `fastmcp.Client` against the module-level server objects; the new wiring tests follow the same pattern with the client's skills methods.

## Out of Scope

- The FastMCP 4.2 / MCP SDK 2.x upgrade itself (done separately by the developer beforehand).
- Removing the noop tool. It addresses a separate client problem and needs its own verification.
- Fallback prompt wrappers for clients without Skills-extension support.
- Cleanup or migration of skills previously synced to local projects. The single user deletes them by hand.
- Making the landing page or readiness probe read from the skills provider.
- Showing the Skill Source on the landing page.
- Expressing "user-invoked vs model-invoked" in skill frontmatter.
- Hot-reloading skills at runtime.

## Further Notes

- The new provider validates at construction time, so a mistake in the skill tree surfaces as a startup failure (and a failing test import), not as a missing skill in production.
- FastMCP deprecates in one minor release and removes in the next. The version constraint is part of the developer's separate upgrade change.
- Terms used here (**Skill**, **Skill Source**, **Skill Category**) are defined in `.agents/CONTEXT.md`.
