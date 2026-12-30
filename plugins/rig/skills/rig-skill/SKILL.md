---
name: rig-skill
description: "Load before creating, editing or deleting a rig skill, an AGENTS.md line or a harness or host overlay, and before adding a rule, script or check to any of them."
---

# Writing for Rig

## 1. Subtract first

Find the cause on the remote default branch across skills, `dotfiles/AGENTS.md` and overlays. Narrow or delete it before adding rules. Keep related changes in one PR.

## 2. Placement

- Permanent instructions cover only decisions needed every turn.
- Put procedures in the owning role and occasional cases in its references. Reserve skills for roles, operator commands or distinct request types.
- Host overlays supply missing facts. Omit routine judgment and anything tools already explain.
- Use hooks for necessary enforcement. Scripts must earn their maintenance cost.

## 3. Style

State the constraint once. Keep history in Git and evidence in the PR. Use short triggers and present tense.

## 4. Verification

Exercise the real behavior and report results. For `lane` §1 risks extend existing tests, replacing weaker coverage. Only the operator raises the suite cap. Run `bash scripts/check.sh` before pushing.

## 5. Wiring

Set agent `effort:` explicitly. Keep `README.md`, `dotfiles/harnesses.json`, target contents and references consistent when changing skills.
