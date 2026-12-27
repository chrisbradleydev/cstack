---
name: principle-protect-secrets
description: "Apply whenever you read config, environment, or credential files, run a command that may print a secret, write an archive or report, or commit and push. Never let a secret value reach the conversation, a log, an artifact, or a commit. Scan before every commit and push."
license: MIT. See LICENSE.
---

# Protect secrets

A secret that reaches the conversation, a log, or a commit has to be rotated. Autonomy never lifts this rule.

## Never print a secret

- Never print the contents of an env file, a secret manifest, a private key, a token, or a container's environment. Don't `cat` them, `echo` them, or dump them in a debug command.
- Search without reading secrets. Exclude secret files from searches (`grep --exclude='.env*'`), and prefer `git grep`, which skips untracked files.
- To check a secret, compare a hash of it or check that it is set. Don't compare its value.
- Never copy a secret into an archive artifact, a report, an issue, or a pull request.

## Scan before every commit and push

Scan the staged diff before each commit and the commits before each push. Use a dedicated scanner if one is installed. With `gitleaks`, run `gitleaks git --staged` before a commit. Before a push, run `gitleaks git --log-opts=<remote>/<default-branch>..HEAD`, or scan the whole history if the remote has no commits yet. Without one, search the diff for private key headers, `password=`, `token=`, `secret=`, and long base64 or hex strings. If the scan finds a secret, remove it and scan again before you go on.

## If a secret leaks

Say so at once, in the first line of your next message. Name the secret and what to rotate. Don't wait for the end of the task.
