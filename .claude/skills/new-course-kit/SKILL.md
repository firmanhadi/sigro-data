---
name: new-course-kit
description: Add a new course folder to sigro-data, or update an existing course's README, files or release links, end to end - scaffold, write the README in Indonesian, register it in the root table, verify, self-review, commit. Use for any "add course X" or "update the kit/data for course Y" request.
---

# New or updated course kit

Follow every step in order. Do not report the task as done before step 6 passes.

## 1. Pin down the facts (ask if missing; never invent them)

- Course name (Indonesian) and folder slug (lowercase, hyphens, matches the sigro.id course URL if there is one).
- Release tag: `<slug>-v1` for a new course. For changed data in an existing course: the **next** version
  (`-v2`, `-v3`). Never reuse or overwrite an existing tag: the course videos depend on it.
- Each package file: name, size (decimal comma: `3,5 MB`), what is inside (layers, CRS, row counts).
- Each dataset's source and licence, and which data is synthetic or fictional.

## 2. Scaffold the folder

- `mkdir <slug>` and write `<slug>/README.md` using this shape (copy the tone of `peta-risiko-dbd/README.md`):

```markdown
# <Nama kursus> — data latihan

Kursus <gratis|berbayar> di sigro.id (Firman Hadi).

## Unduhan (rilis `<slug>-v1`)

[`<file>.zip`](https://github.com/firmanhadi21/sigro-data/releases/download/<slug>-v1/<file>.zip) (<ukuran>).

| Berkas | Isi |
|---|---|
| `<berkas>` | <CRS, layer, jumlah fitur, kolom> |

**<Data mana> adalah data SINTETIS untuk latihan.** <Apa yang tidak boleh disimpulkan darinya.>

## Sumber dan lisensi

- **<Dataset>** — <pemilik>, <lisensi>.
```

- Only small support files go in the folder (models, SQL, short scripts, styles). Anything over 2 MB, any
  `.zip`, answer keys and course-building code stay out.
- Notebooks: clear outputs (`jupyter nbconvert --clear-output --inplace <nb>`).
- Bilingual course: write both `README.md` and `README.en.md` (or `.id.md`) and keep them in step.

## 3. Register it in the root README

Add or update the row in the table in `README.md`: course name, `` [`<slug>/`](<slug>/) ``, every download
link for the current release, sizes in the same order. Keep the table sorted as it is (newest courses last).
If the course uses a new data source, add its licence to the **Lisensi mengikuti sumbernya** list.

## 4. Verify (the "does it actually work" step)

- `python3 scripts/check.py` must print `OK`. Fix every problem it lists; never edit the checker to pass.
- If you added a script, run it the way the README tells participants to (`bash -n` at minimum for shell,
  `python3 -m py_compile` for Python), and make every path in the README match a real file name.
- Release links: if the release already exists, confirm each asset name with `gh release view <tag>`.
  If it does not exist yet, say so in your summary: Firman creates releases himself.

## 5. Self-review before showing Firman

Read your diff (`git diff`) as a reviewer and check:

- [ ] Every number in the README (rows, features, sizes, CRS) comes from the files, not from memory.
- [ ] Synthetic or fictional data is labelled in bold, and nothing presents it as real.
- [ ] Every dataset has a named source and licence; nothing third-party and copyrighted is included.
- [ ] Indonesian is plain and consistent with the other READMEs; sizes use a decimal comma.
- [ ] No answer keys, no course-building code, no credentials or `.env` contents.

Fix what fails, then rerun step 4.

## 6. Commit

On a branch (never `main`): `git switch -c <slug>/<topic>` if needed, then
`git commit -m "<slug>: <what changed>"`. Summarise for Firman: what changed, the release he still needs to
create or upload (tag and file names), and anything you could not verify.
