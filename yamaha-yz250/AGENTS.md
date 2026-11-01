# Yamaha YZ250 project workflow

## Persistent user preference: GitHub synchronization

The user explicitly authorized uploading this project's files and future completed work to:

- Repository: `https://github.com/Washan1rx/roblox-ai-builder`
- Branch: `main`
- Project folder: `yamaha-yz250/`
- Local checkout: `work/github-upload/`

After every completed meaningful project stage that creates or changes files, synchronize the project's deliverables and supporting source scripts to that folder. Include updated Blender/FBX files, textures, renders, documentation, and verification results. Preserve previous model versions. This standing authorization covers ordinary project commits and pushes without asking again.

Use `work/prepare_github_upload.py` to refresh the staged project snapshot, then inspect the scoped diff, commit project changes, push, and verify the remote head. Maintain the project's README so it identifies the current model version. Large binary design files use the project's existing Git LFS patterns. Check for remote changes before pushing and preserve other work in the repository; never force-push or overwrite unrelated files.

Only synchronize files belonging to this project. Exclude the nested Git checkout, caches, temporary test directories, credentials, tokens, and private keys. Preserve required attribution and source permissions. If synchronization fails, retain the local work and tell the user the upload is incomplete; do not claim success.

This is synchronization performed while working on the project, not a background watcher or scheduled upload service. Do not claim that edits made outside the active workflow are uploaded automatically.

## Modeling

Keep the user's original `Downloads/Yamahayz250.blend` and existing delivered versions intact. Save new revisions under `outputs/`. Continue the approved blue/white supermoto styling unless the user changes it. The detailed version still requires optimization and actual Studio import testing before claiming Roblox readiness.
