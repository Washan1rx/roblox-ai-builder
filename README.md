# Roblox AI Builder

Experimental tools for generating Roblox Studio environments and assets through a local Roblox MCP connection.

**Status:** experimental / work in progress. The scripts have not yet been verified across clean machines or Roblox Studio versions. Review generated content in Studio before saving or publishing a place.

## Current tools

| Command | Script | Purpose |
|---|---|---|
| `npm run build:city` | `roblox-ai-builder.mjs` | Connects to Roblox Studio and offers to generate the Los Santos V7 environment. |
| `npm run build:hypercar` | `hypercar-builder.mjs` | Connects to Roblox Studio and generates a procedural hypercar model. |
| `npm run check` | Node.js syntax checks | Checks both JavaScript entry points without connecting to Studio. |

The city and hypercar builders both require an explicit `YES` confirmation. If multiple Studio sessions are connected, each script asks you to select the exact Studio ID. The hypercar builder warns that it replaces existing models with its reserved names.

## Requirements

- Windows, because the current connection scripts launch `cmd.exe`.
- Node.js with npm.
- Roblox Studio installed and open with a place in Edit mode.
- A Roblox MCP server configured and running locally, with the expected `mcp.bat` launcher available in `%LOCALAPPDATA%\Roblox`.
- Roblox Studio MCP tools named `list_roblox_studios` and `execute_luau`.

The MCP server setup is external to this repository. This project does not install or configure that server automatically.

## Setup

1. Install Node.js and npm.
2. Clone this repository and open a terminal in its root folder.
3. Install dependencies:

   ```powershell
   npm install
   ```

4. Open Roblox Studio, open a place in Edit mode, and make sure your local Roblox MCP server is running.
5. Check the scripts:

   ```powershell
   npm test
   ```

6. Run the city generator:

   ```powershell
   npm run build:city
   ```

   Or run the hypercar generator:

   ```powershell
   npm run build:hypercar
   ```

## Safety and project files

- Test in a separate Roblox place, not in a production experience.
- Review Luau code before running it; generation scripts create and delete named Workspace objects.
- Save a backup of your place before testing.
- Never commit Roblox cookies, API keys, access tokens, passwords, or private place files.
- Large generated assets and local logs should not be committed unless they are essential and appropriately licensed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports should include the command used, Node.js version, Roblox Studio version, MCP server setup, and the complete relevant error message.

## Project status

See [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) for known limitations and the next milestones.

## License

No repository license has been published. All rights are reserved by default; do not assume the code or assets may be reused or redistributed.
