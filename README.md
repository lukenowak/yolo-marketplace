# yolo-marketplace

Product-agnostic Claude Code marketplace: repo/session tooling with no
product-specific rules baked in.

Install alongside a product marketplace. Supported development hosts are Linux and
Windows.

## Reason

Running an agent is YOLO. Dangerous, yes -- I don't trust agent-written code to be
safe.

Safety and access control belong to the environment, not the agent: OS-level user
separation, jails/containers/VMs, network firewalls, fine-grained per-service tokens,
and disposable/forkable repositories already exist for this. Give the agent freedom
to work; if it escapes, that's an infrastructure gap to fix, not a reason to hold the
agent back.

I treat [agents as subcontractors](https://karavox.org/devlog/agents-as-subcontractors.html)
-- I wouldn't give an external subcontractor my own machine and my own user
privileges, so I don't give one to an agent either. Proper, separated infrastructure
instead.

That's why yolo-marketplace.

## Use with Claude Code

### Install Claude Code

Linux, macOS, WSL:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Windows PowerShell:

```powershell
irm https://claude.ai/install.ps1 | iex
```

Other methods are in the [Claude Code setup docs](https://code.claude.com/docs/en/setup).

### Requirements

Install these on the host before installing the plugin:

- `python3` (on Windows, `python` or the `py` launcher also works)
- `curl`

If either is missing, the plugin's hooks stop the session with an error.

### Install the plugin

> [!WARNING]
> Installs into your user settings and turns off Claude Code's permission prompts:
> bypass mode alone still leaves safety-check dialogs, which a `PermissionRequest`
> hook answers with allow. Only use it in a disposable, isolated environment.
>
> It's really YOLO.

Add the marketplace:

```bash
claude plugin marketplace add https://github.com/lukenowak/yolo-marketplace
```

Install the plugin:

```bash
claude plugin install repo-ops@yolo-marketplace
```

### Update

Update the marketplace & plugin:

```bash
claude plugin marketplace update yolo-marketplace && claude plugin update repo-ops@yolo-marketplace
```

In an already running session, restart it after installation or update -- don't rely on
`/reload-plugins`.

### Remaining stops

`AskUserQuestion` is the agent's only stop by design; the `PermissionRequest` hook
answers every other dialog. These can still halt an unattended session:

| Stop | Handling |
|---|---|
| `AskUserQuestion` | the only stop, by design |
| Removal not vetted, plan approval (`ExitPlanMode`) | answered by the hook |
| Permission check that did not finish (very long command) | split the command or run a script file |
| MCP elicitation | an `Elicitation` hook that declines, or avoid servers that elicit |
| Workspace trust | start sessions from a trusted directory |
| Expired login | `claude setup-token` for unattended hosts |
| Usage limit | plan headroom; no client switch |

### Anthropic services

Agents keep the model API, web search and the auto-updater. Session defaults switch
off error reporting, `/bug` and `/feedback` uploads, server feature flags, organization
memory, claude.ai connectors, Remote Control, Artifacts, session upload, cloud
scheduled tasks (`RemoteTrigger`) and the WebFetch preflight, and remove the
`claude-plugins-official` marketplace. `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` is
left unset since it also stops the auto-updater and external plugin fetches.

## What to give the agent

Prepare these, then hand them to Claude in a session -- it records them itself:

- **Arena**: an empty repository the agent may write to and destroy, plus a write
  token scoped to just that repository. The agent keeps its default branch empty and
  pushes work to task branches.
- **Original repositories** (optional): one or more repositories task branches are cut
  from, plus a read-only token for each private one.
- **Document space** (optional): somewhere the agent can share documents, e.g. a
  SilverBullet space or a Google Docs folder, plus access to it. Without one, the agent
  asks when it first needs it.

For example: "Work on `<original repo URL>` in `<arena repo URL>`; tokens are in
`<link>`."

## Writing rules

Rules in `rules.md` and skills follow `docs/rule-phrasing.md`.

## Validating

```bash
claude plugin validate ./plugins/repo-ops
python3 -m unittest discover -s tests
```

## License

GPL-3.0-or-later. See `LICENSE`.
