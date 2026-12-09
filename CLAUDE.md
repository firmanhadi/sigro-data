# CLAUDE.md — sigro-data

Practice data and small support files for the courses at [sigro.id](https://sigro.id) (Firman Hadi).
Large data packages are **not** in git: they are GitHub Release assets, one release per course.

## Commands

```bash
python3 scripts/check.py          # all checks; must pass before you say a task is done
git config core.hooksPath .githooks   # once per clone: enables commit-msg + pre-push hooks
```

The Stop hook runs `scripts/check.py` automatically and will not let you finish while it fails.
Fix the cause; never weaken a check to make it pass (see the `update-harness` skill for real rule changes).

## Layout

- One top-level folder per course, named with the course slug (e.g. `peta-risiko-dbd/`).
- Each course folder has a `README.md`. Bilingual courses add `README.en.md` or `README.id.md`
  (`insar-licsbas/`, `maxent-sdm/`). Keep both language versions in step.
- The root `README.md` table lists every course folder with its release download links and sizes.
- `scripts/`, `.claude/`, `.githooks/`, `.github/` are repo tooling, not courses.

## Rules for content

- **Write course content in Indonesian** (formal, plain). Use a decimal comma in sizes and numbers: `0,1 MB`, `3,5 MB`.
- **Frozen data.** Numbers in the course videos are computed from the released packages. Never change a released
  data file (e.g. `*/data/raw/*`). Changed data means a new release `<folder>-v2`, `-v3`; the old release stays.
- **Release tags are `<folder>-v<N>`** and download links use
  `https://github.com/firmanhadi21/sigro-data/releases/download/<folder>-v<N>/<file>.zip`.
- **Every course README** has a title `# <Course name> — data latihan | paket latihan | paket kursus | kit`,
  says which release to download (new READMEs: a `## Unduhan (rilis \`<tag>\`)` section with a file table),
  and ends with `## Sumber dan lisensi` (or `## Lisensi`). Every dataset names its source and licence
  (ODbL, CC BY 4.0, …).
- **Synthetic or fictional data is labelled in bold** in the README (`**... data SINTETIS untuk latihan.**`).
- **Never commit:** answer keys, the code used to build the course, third-party copyrighted material
  (e.g. Peta Rupabumi scans), `.zip` packages, or files over 2 MB. Notebooks are committed without outputs.
- Credentials (`DATABASE_URL`, `EE_KEY`, `EE_PROJECT`) come from the environment, never from files in the repo.

## Git

- Commit subject: `<scope>: <description>`, where scope is a course folder or one of
  `repo`, `readme`, `harness`, `ci`, `scripts`. Example: `peta-risiko-dbd: add rainfall stations to README`.
- Work on a branch; never force-push and never push to `main` directly.
- Creating, editing or deleting GitHub Releases always needs Firman's explicit approval.

## Tools

- Context7 MCP (`.mcp.json`) gives current docs for libraries the kits use (geopandas, osmnx, papermill,
  earthengine-api, streamlit). Use it before writing code against a library version you are unsure of.
- Skills: `new-course-kit` (add or update a course folder end to end), `update-harness` (change these rules,
  hooks or checks).
