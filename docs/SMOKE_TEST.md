# Manual Roblox Studio smoke test

These checks require Windows, Roblox Studio, and the separately configured MCP server. Run them in a **new disposable place**, not in a production experience.

## City generator

1. Open a blank test place in Roblox Studio.
2. Run `npm run build:city`.
3. If multiple Studio sessions are listed, enter the ID of the disposable test place.
4. Confirm that the script describes the model it may replace.
5. Enter anything other than `YES`; verify that the script exits without sending Luau.
6. Run it again and enter `YES`.
7. Verify that `Workspace/LOS_SANTOS_V7` appears and inspect the generated roads, buildings, beach, park, and lighting.
8. Save, close without saving, reopen, and repeat to check repeatability.

## Hypercar generator

1. Open a separate blank test place.
2. Run `npm run build:hypercar`.
3. Confirm that the script warns about the reserved model names.
4. Enter anything other than `YES`; verify that no model is created or replaced.
5. Run it again and enter `YES`.
6. Verify that `Workspace/LOS_SANTOS_HYPERCAR` appears, inspect the model, and check its position and geometry.
7. Repeat in a disposable place containing a test model named `LOS_SANTOS_HYPERCAR` to verify the replacement behavior.

## Record results

For each run, record the date, Windows version, Node.js version, Roblox Studio version, MCP server version, command, result, and any relevant Studio Output errors. Do not mark an integration test as passed based only on a successful MCP request; inspect the actual place in Studio.
