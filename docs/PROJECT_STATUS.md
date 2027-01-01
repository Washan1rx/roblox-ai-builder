# Project status

Last reviewed: 2027-01-01

## What can be established

The repository history shows a multi-project workspace rather than one narrowly scoped, versioned library. It includes Roblox and Blender development work, supporting scripts and logs, and a historical archive under `history/2026-11-20/`.

The archive itself documents its limitations: it is not a full conversation export, and some referenced binary assets are inventoried rather than stored in the repository. Some recorded requirements are proposals, not evidence that the feature was implemented or tested.

## What is not yet verified

The following have not been established by this documentation pass:

- A single primary product or supported component.
- A reproducible clean installation.
- A complete list of supported operating systems and dependency versions.
- Automated tests or a verified build pipeline.
- A tagged stable release or compatibility guarantees.
- A license permitting public reuse.

Do not interpret the presence of a script, log, design note, or archived requirement as proof that a feature currently works.

## Recommended project milestones

1. **Choose the maintained component.** Identify one project as the primary active project and move unrelated experiments into clearly labelled archive folders only when their history and dependencies are understood.
2. **Document the environment.** Record exact software versions, dependencies, setup steps, and launch instructions.
3. **Create a minimal verification path.** Add a small test or manual smoke-test checklist that another person can follow from a clean checkout.
4. **Separate source from generated material.** Keep caches, large model files, local outputs, and private data out of Git.
5. **Choose a license deliberately.** Confirm ownership and third-party asset terms before publishing a license.
6. **Invite focused contributions.** Open issues only for tasks that can be described, reproduced, and reviewed.

## How to update this page

When a milestone is completed, record the date, exact component, commit or release, test environment, and observed result. Avoid claims such as "fully working" unless the relevant behavior has been verified.
