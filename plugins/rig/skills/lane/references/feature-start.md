# Starting a feature: research once, decide, record

A feature, a new surface or a decision other work will build on is researched once. Later work reads the decision instead of redoing the research.

## 1. Research

- Read the repo's scale doc first (`scale-and-standards.md`); every option is judged against it.
- Run `why-first.md` on every subject the feature touches: comparables, standards and libraries, in one sweep up front. A brief that sets product scope reads the comparables before it goes out.
- Survey maintained libraries for every surface the feature touches, including handwritten code it is about to change. Read their primary docs. Handwritten code is accepted only for the product's own logic, or when no library fits.

## 2. Decide and record

The decision goes in the surface file; in a project without one, in the umbrella issue, in one comment the body links:

- the choice, and what it replaces;
- the options weighed, one line each with its verdict;
- **Revisit when**: the conditions that would reopen it, each one observable. A version or premise it rests on, a limit it would hit, a cost that would flip it.

The PR body carries a `Libraries considered` section: the options, the URLs read, what each would replace and the verdict. Adopting a library deletes the code it replaces; the PR lists what was removed and the net change in product code.

## 3. Later work reads the decision

A later lane on the same surface reads the recorded decision and builds on it. It researches again only when a `Revisit when` condition fires, or when it meets a blocker big enough to change the choice; it then says which one in the same place before any code. Otherwise the decision stands, even when the lane would have chosen differently.
