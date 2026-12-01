# Rules for every agy run

## Work orders
1. Do exactly what the work order says, in its order. Read only the files it names and what they directly need; do not explore git history, other branches or unrelated files unless it asks.
2. Try a fiddly command (quoting, escapes) in a scratch file you then run, not by trial and error in one-liners.
3. Run the verify command once at the end, not after every edit, and not again after committing.
4. Report what you did with the raw output of the verify command. Mark anything you could not confirm.
5. Code: keep it simple, use the repo's existing libraries, match the surrounding style. Comments: at most one short line for a non-obvious constraint.
