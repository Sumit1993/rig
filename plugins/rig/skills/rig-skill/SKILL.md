---
name: rig-skill
description: "Load before creating, editing or deleting a rig skill, an AGENTS.md line or a harness or host overlay, and before adding a rule, script or check to any of them."
---

# Writing for rig

A rig skill is procedure an agent loads on demand: the description says when, the body says what to do. `writing-for-agents` holds the general craft; this file holds only what rig decides.

## 1. Subtract first

Adverse behaviour usually comes from a line that already exists. Find it before writing anything: search the skills, `dotfiles/AGENTS.md` and the overlays on the default branch, never a local copy. Delete or narrow that line. Add only when nothing existing causes or covers the case.

Extend the skill that owns the surface before starting a new one. Related changes go in one PR.

## 2. Where it goes

- A rule every turn needs: one line in `dotfiles/AGENTS.md`.
- Procedure: the role that does it (`organizer`, `pr-watcher`, `lane`, `judge`). What the role needs every time goes in its SKILL.md, a sub-case in its `references/`. A new top-level skill is a new role, a command the operator types, or a door a plain ask of theirs must open.
- What a current model does well unprompted: nowhere. Write down what the operator decided and what no tool says.
- A fact a host does not tell an agent itself: `dotfiles/host/<name>.md`. What a harness already exposes (its tools, checkouts, waits, subagents, a thread's own name, model and effort) is never restated. Skills name the action, never the tool.
- Behaviour that must hold whatever the prose says: a hook. A rule against a workaround invites the next workaround; say what good looks like and gate the harm.

## 3. Shape

- Prose over scripts. A script earns its place only when it does what prose cannot.
- Generic over specific: "read every CodeRabbit comment", not which comment, section and label.
- One point per sentence, in the present tense. Evidence goes in the PR body and the story in the issue; the lint rejects dates and history.
- No tool names the tool definitions already carry.
- tstack's skills, 2 to 5 KB each, are the size to aim for. The lint caps the description at 250 characters and the body at 1,500 words; a sub-case moves to `references/`.

## 4. Tests

rig serves one person and is never deployed. It has to work, so try a change once by hand, on the real thing, and put what you saw in the PR.

- A change adds no test, unless a silent failure could lose work, merge the wrong thing or block the operator. Then it is one case in the file that already covers that script, and it replaces a weaker case where it can.
- No tester seat, no test for wording, output format or rare input, and no new test file.
- The doc lint fails when all tests together pass its line cap. Cut a case to fit; only the operator raises the cap.

## 5. Wiring

Every rig agent names its own `effort:`; one without it runs at the harness's settings default, not the parent's level. A new skill gets a row in `README.md` and an entry in each `dotfiles/harnesses.json` target that should carry it; the build fails on an unlisted skill or on a pointer to a skill a target lacks. A deleted skill leaves no pointer behind: grep its name. `bash scripts/check.sh` passes before the push.
