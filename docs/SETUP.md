# Local setup and troubleshooting

This guide covers the current Windows-based workflow. The Roblox MCP server is a separate dependency and is not installed by this repository.

## Before running

1. Install Node.js and npm.
2. Install Roblox Studio.
3. Configure the local Roblox MCP server separately.
4. Confirm that the server's `mcp.bat` launcher is available at `%LOCALAPPDATA%\Roblox\mcp.bat`.
5. Open a Roblox place in Studio's Edit mode and make sure the MCP server exposes `list_roblox_studios` and `execute_luau`.

## Install and verify

From the repository root:

```powershell
npm install
npm test
```

`npm test` currently performs JavaScript syntax checks only. It does not launch Roblox Studio or verify the generated world.

## Run a generator

```powershell
npm run build:city
```

The city script lists connected Studio sessions and asks for the exact confirmation `YES` before sending its Luau generation script.

To generate the hypercar instead:

```powershell
npm run build:hypercar
```

The hypercar script currently executes as soon as it finds a connected Studio session. Use a disposable test place and save a backup first.

## Troubleshooting

- **No connected Studio sessions:** open a place in Roblox Studio, check that the MCP server is running, and retry.
- **Cannot find `mcp.bat`:** verify the external MCP server installation and the expected launcher path.
- **Missing MCP tool:** check that the server exposes both `list_roblox_studios` and `execute_luau`.
- **Generation error:** keep the full terminal output and Roblox Studio output; include both in a bug report.

## Current verification boundary

A passing `npm test` means only that Node.js can parse the two JavaScript entry points. It does not prove that the external MCP server is configured, that a Studio session is reachable, or that the generated Roblox content looks or behaves as intended.
