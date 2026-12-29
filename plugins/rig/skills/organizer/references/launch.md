# The brief

Use a top-level thread for the owner. Reconfigure only idle threads.

```
lane. Card PL-20.
Task: build
Organizer: <your thread id or link>
Watcher: self
```

Give the outcome, acceptance checks and boundaries. Leave the breakdown to the owner.

- `Task` is a kind from `models.md`. A brief for another repository adds `Project: <its name>`, and that project's model level and board apply.
- Start with `clientRequestId` `lane-<repo>-<card>-1`. Retry unchanged. For takeover increment the attempt and include `Takes over: <prior ID> <terminal status>`.
