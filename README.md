# mixamo-mcp

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-Chromium-45A02D?logo=playwright&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-server-7B61FF)
![Platform](https://img.shields.io/badge/Platform-Linux-00A699?logo=linux&logoColor=white)
![Last commit](https://img.shields.io/github/last-commit/toprakpt1/mixamo-mcp)
![Stars](https://img.shields.io/github/stars/toprakpt1/mixamo-mcp?style=social)

## About

A Playwright-based automation tool for [Mixamo](https://www.mixamo.com). It ships two front ends over the same browser session:

- an interactive **CLI operator** (`main.py`) for quick manual work
- an **MCP server** (`mcp_server.py`) so Claude Code / OpenCode can drive Mixamo as tools

Mixamo has no public API — browsing, parameter changes and downloads all happen through the real site in a persistent Chromium profile. Log in once with your Adobe ID; the session is then reused by both front ends.

## Features

- Browse and search animations (with IDs for direct selection)
- Change animation parameters: Overdrive, Arm-Space, Trim, Mirror, In Place
- Upload custom characters (FBX / OBJ / ZIP) through the Auto-Rigger
- Download animations with the active character (FBX for Unity/Unreal, Collada)
- Persistent browser session — log in once, stays logged in
- MCP tools for agent-driven workflows

## Requirements

- Linux with a desktop session (`DISPLAY`) or Windows with an interactive desktop, for the one-time login
- Python 3.11 (3.14 also works, but 3.11 is recommended)
- Linux: `uv` is optional but makes setup faster. Windows: PowerShell + `py` launcher.

## Installation

### Linux — one-liner (curl)

```bash
curl -fsSL https://raw.githubusercontent.com/toprakpt1/mixamo-mcp/main/install.sh | bash
```

This clones (or updates) the repo in `~/mixamo-mcp`, creates `.venv`, installs `requirements.txt`, downloads Playwright's Chromium and prints the login command. Set `MIXAMO_MCP_DIR=/path/to/dir` to use a different location. Safe to re-run.

### Linux — from a clone

```bash
git clone https://github.com/toprakpt1/mixamo-mcp.git
cd mixamo-mcp
./install.sh
```

### Windows — one-liner (PowerShell)

```powershell
irm https://raw.githubusercontent.com/toprakpt1/mixamo-mcp/main/install.ps1 | iex
```

This clones (or updates) the repo in `%USERPROFILE%\mixamo-mcp`, creates `.venv\Scripts\python.exe`, installs the dependencies and Chromium. Set `$env:MIXAMO_MCP_DIR` first to use a different folder. Safe to re-run.

### Windows — from a clone

```powershell
git clone https://github.com/toprakpt1/mixamo-mcp.git
cd mixamo-mcp
.\install.ps1
```

### Manual setup (Linux)

```bash
cd mixamo-mcp

uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m playwright install chromium
```

Without `uv`:

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
```

## One-time login

Linux:

```bash
.venv/bin/python login.py
```

Windows:

```powershell
.\.venv\Scripts\python.exe login.py
```

A visible Chromium window opens. Click **Log in** on Mixamo and finish the Adobe sign-in. Do not close the window until the terminal confirms that the session was saved. The session lives in `browser_profile/`.

## CLI usage

```bash
.venv/bin/python main.py
```

| Command | Description |
|---|---|
| `list [query]` | List animations, optionally filtered by a search query |
| `select <id>` | Select an animation by ID |
| `set inplace true/false` | Toggle In Place (only shown for root-motion animations) |
| `set mirror true/false` | Toggle Mirror |
| `set overdrive <0-100>` | Set Overdrive |
| `set arm-space <0-100>` | Set Character Arm-Space |
| `upload <path>` | Upload a character (fbx/obj/zip) |
| `next` / `back` / `close` | Auto-Rigger steps |
| `download <path> [format=fbx_unity] [skin=false] [fps=30]` | Download the selected animation |
| `status` | Show current screen and animation state |
| `quit` | Exit |

## MCP server

Use absolute paths to your checkout (replace `/path/to/mixamo-mcp` below):

```json
{
  "mcpServers": {
    "mixamo": {
      "command": "/path/to/mixamo-mcp/.venv/bin/python",
      "args": ["/path/to/mixamo-mcp/mcp_server.py"]
    }
  }
}
```

On Windows, point `command` at the venv's `Scripts\python.exe` (see `.mcp.windows.json.example`):

```json
{
  "mcpServers": {
    "mixamo": {
      "command": "C:\\Users\\<you>\\mixamo-mcp\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\<you>\\mixamo-mcp\\mcp_server.py"]
    }
  }
}
```

For OpenCode, register the same server under `mcp.mixamo` in `~/.config/opencode/opencode.json`. After changing server code, reconnect it via `/mcps`.

| Tool | Description |
|---|---|
| `status()` | Current screen, character, animation and parameters |
| `list_animations(query)` | Search / list animations |
| `select_animation(id)` | Select an animation by ID |
| `set_param(name, value)` | `inplace`, `mirror`, `overdrive`, `arm-space`, `trim`, `trim_start`, `trim_end` |
| `upload_character(path)` | Upload a character to the Auto-Rigger |
| `download_animation(path, format, skin, fps)` | Download the selected animation |
| `confirm_review()` | Confirm the Auto-Rigger review step |
| `close_upload_modal()` | Dismiss the upload modal |

Download formats: `fbx_unity` (default), `fbx`, `fbx_ascii`, `fbx_7.4`, `fbx_6.1`, `collada`.

## Verified example

End-to-end run on Linux + Chromium:

```
status()                             → logged_in: True, character: X Bot
list_animations("idle")              → 507 results; 117780901 = Idle (Standing Idle)
select_animation("117780901")        → settings panel rendered
set_param("overdrive", "75")         → applied via real keyboard input
download_animation("/tmp/idle.fbx")  → Kaydara FBX 7.4, ~770 KB
```

For root-motion animations such as `walking`, `inplace` is also available and `set_param("inplace", "true")` works. On animations like `idle` the tool explicitly reports that the control is not shown.

## Notes

- `main.py`, `login.py` and `mcp_server.py` share the same browser profile; run only one at a time.
- Mixamo updates its DOM from time to time — CSS selectors in `screens/*.py` and `mcp_server.py` may need adjusting.
- Sliders are React-controlled, so values are set with real keyboard input; a JS value setter is overwritten on re-render.
- Both `mcp` 1.x and 2.x are supported (FastMCP / MCPServer are selected automatically).
