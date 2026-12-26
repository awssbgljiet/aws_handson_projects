# Contributing & Folder Ownership

This repository hosts **3 independent project tracks**, maintained by 3 different people:

| Folder | Owner |
|---|---|
| [`Mithil_Dave/`](Mithil_Dave/README.md) | `@MITHIL-07` |
| [`Vrund_Jotania/`](Vrund_Jotania/README.md) | `@Vrund2007` |
| [`Yash_Kshatriya/`](Yash_Kshatriya/README.md) | `@Yash19k` |

Each folder is **100% self-contained** — no code, config, or script in one folder depends on another.

---

## Simple Rules

1. **Only edit inside your own folder** (e.g., `Mithil_Dave/...`, `Vrund_Jotania/...`, or `Yash_Kshatriya/...`).
2. **Do not edit another person's folder** or shared root files (`README.md`, `.gitignore`, `.github/`) unless coordinated via a Pull Request.
3. **Never commit secrets or real local config files** (`.env`, `*.tfvars`, AWS keys, tokens).

---

## Safe Workflow (Use a Branch + PR)

```bash
# 1. Get the latest changes
git checkout main
git pull origin main

# 2. Create a short-lived branch for your folder
git checkout -b mithil/update-contact-form   # use your name + short task

# 3. Stage ONLY your own folder (prevents touching anyone else's files)
git add Mithil_Dave/
git status                                  # verify only your folder appears

# 4. Commit and push your branch
git commit -m "Update contact form README"
git push -u origin mithil/update-contact-form
```

Then open a **Pull Request** on GitHub. Because of [`.github/CODEOWNERS`](.github/CODEOWNERS), GitHub automatically notifies the owner of any folder touched by the PR.

---

## One-Time GitHub Setup (To Enforce Protection)

A repo admin should turn on branch protection once so no one can accidentally push over another person's folder on `main`:

1. Open **Settings → Rules → Rulesets → New ruleset → New branch ruleset** *(or **Settings → Branches → Add branch protection rule**)*.
2. Target branch: **`main`**.
3. Enable:
   - **Require a pull request before merging**
   - **Require review from Code Owners**
   - **Block force pushes**
4. Click **Create** / **Save changes**.

Make sure `@MITHIL-07`, `@Vrund2007`, and `@Yash19k` are added as collaborators (or members of the `awssbgljiet` org with Write access) so GitHub can assign them as Code Owners.

> **Note on existing files:** If each person wants to update their own projects in *completely separate* GitHub repositories later, their folders already have zero cross-folder dependencies and can be moved out cleanly at any time.
