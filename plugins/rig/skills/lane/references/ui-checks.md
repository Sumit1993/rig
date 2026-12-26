# UI checks: things to do on the built screen

Review guidance is advice, and a reviewer can agree with all of it and still miss a flaw. These are actions with a pass or a fail. Run them on the running app with mixed, realistic data, and keep the shot that shows each result. A score never outranks a failed check.

## 1. Before designing

**Order and reason.** Take the best comparable product. List its parts top to bottom, with why each sits there and what it does when empty. Drop or move a part only for a written reason.

## 2. The checks

Draw a grid first: one row per check and one per rule the operator has stated, one column per surface the change draws, such as a list, a card, a panel, a header and the phone. Every cell holds a pass, a fail or a reason it does not apply. An empty cell is a fail, so a rule stated about one surface is tried on all of them.

| Check | Do | It fails when |
| --- | --- | --- |
| Switch | Open six unlike records one after another. Then put one item per state side by side, and hover each | A part resizes or changes what it means with the state, or anything already on screen moves while an agent works. Only an icon, a colour or a value may change; a fact with nothing to show is not shown, with no empty row or placeholder |
| Crowd | Put a dozen items in the loudest state at once | The surface becomes a wall of that state, or pushes its fixed parts away |
| Fold | Repeat the look with each side panel open and closed, narrow, and on a phone | Parts overlap, are cut mid-row, or an action is lost |
| Press | Press every control | It only opens something that holds the real control, and that control would fit in its place without changing the shape Switch protects |
| Next step | Find every problem the screen reports | The action that fixes it is not beside it |
| Which one | Read every status aloud | It invites "which?", "why?" or "what kind?" |
| Count | Match every count and list to its rows | They differ, or a list stops without saying how many more |
| State table | One line per state, one column per surface: icon, colour, word | A state has two looks, two states share one, or a stranger cannot name it |
| Twice | Look for one fact shown more than once in a view | The second adds nothing and is not a fixed place that differs between records |
| Loudest three | Blur the shot and name what stands out | One is not what the person should act on, or a button outweighs the question it answers |
| Whose | Find items shown away from their home | One does not name its project or owner |
| Looks like it | Look at each control and each plain text | Choices have no radio or tick marks, or text and controls look alike |
| Slow | Load with a server that takes three seconds | It says "none" before it knows, blanks a fact it had, or shifts as data arrives |
| Wait | Act on an item, keep the pointer there, and wait ten seconds | It moves under the pointer, or the result undoes itself |
| Every way in | Hover, right-click, drag, use the keyboard and touch each kind of item | One kind lacks what its siblings offer |

Press and Next step give way where the act is hard to undo or needs reading first: the second step stays (`slip-proofing.md`).

## 3. Who runs them

The author runs all of them before asking for a review. The design reviewer runs them again without the author's notes. Where the operator's taste is the bar, one more judge gets only the app, the comparable product and the operator's own words.

## 4. How the list learns

- An operator's remark on a screen that passed is a gap here. Fix the check that should have caught it, or add one, and show it failing on the old screen.
- The same kind of remark twice becomes a script in the product's own UI check. Switch, Count, Slow and Wait can be measured.
- A check that has caught nothing across several changes is deleted.
