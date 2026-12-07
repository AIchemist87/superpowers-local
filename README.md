# Superpowers Local

A nine-skill edition of [Jesse Vincent’s Superpowers](https://github.com/obra/superpowers) for Codex and Claude Code. Version `7.0.2-local.2` is based on upstream `v7.0.2` at commit `22f0b463e7a5e579904dd6211a520321035526f7`. Both packages use the same skill instructions. Claude Code also loads the customized introduction through its session startup hook.

## Skills

| Included | Excluded |
| --- | --- |
| `brainstorming` | `dispatching-parallel-agents` |
| `diagnosing-superpowers` | `executing-plans` |
| `receiving-code-review` | `finishing-a-development-branch` |
| `requesting-code-review` | `subagent-driven-development` |
| `systematic-debugging` | `test-driven-development` |
| `using-superpowers` | `using-git-worktrees` |
| `verification-before-completion` | |
| `writing-plans` | |
| `writing-skills` | |

The planning template hands approved work back to the current session. Code review uses the diff directly. Debugging and verification use checks suited to the change. The retained skills can complete their work without requiring any of the six excluded workflows.

## Install the tagged version

Use the commands for each application you want to configure. They register this fork as `superpowers-local` and install the plugin for your user account. The Claude Code commands assume the `claude` executable is on your shell path.

### Codex

```sh
codex plugin marketplace add https://github.com/AIchemist87/superpowers-local.git --ref v7.0.2-local.2
codex plugin add superpowers@superpowers-local
codex plugin list --marketplace superpowers-local --json
```

### Claude Code

```sh
claude plugin marketplace add 'https://github.com/AIchemist87/superpowers-local.git#v7.0.2-local.2' --scope user
claude plugin install superpowers@superpowers-local --scope user
claude plugin list --json
```

Open a fresh session to load the installed skills. Both clients should report version `7.0.2-local.2` and show nine skills under the `superpowers` namespace.

## One-command update on macOS

Run the updater from a checkout of this fork.

```sh
./update-superpowers
```

The command uses Python 3.11+, Git, and an authenticated `gh` CLI with push access to this fork. It finds Codex and Claude Code on your shell path or in their installed Mac app bundles. To run it from any directory, copy the executable to `~/.local/bin/update-superpowers` and invoke it by that path.

The updater reads the latest stable upstream release and this fork’s `main` in a temporary directory. For a newer release it applies the saved patch, builds both packages, checks the nine skill names and contents, and validates the Claude Code manifests. An inventory change, patch conflict, or detected reference to an excluded workflow stops publication for review. For a compatible release it pushes the commit and a new personal tag together, verifies a fresh checkout of that tag, then switches both clients. Open a new session in each app to load the update.

Use `./update-superpowers --check` to preview a candidate or check the installed packages. Rerunning the normal command verifies the latest published edition and repairs a client that missed it. If a client switch fails, the updater attempts to restore the previous tag for each client it touched. The published tag remains available for a retry. See [Manual upgrades](#manual-upgrades) to resolve upstream changes or roll back.

## Manual upgrades

Both apps are pinned to a release tag in this fork. An upstream release becomes available on your Mac after you build a filtered edition, publish a new tag in this repository, and point each app at that tag.

### Prepare the upstream release

1. Choose the latest stable tag from the [upstream releases](https://github.com/obra/superpowers/releases). Check out that tag in a separate directory. Use the [reproduction commands](#reproduce-or-maintain-the-packages) below, substituting the new upstream tag in the clone command.
2. Run `git apply --check` before applying `customizations.patch`. If it reports a conflict, port the affected edits to the new upstream checkout and regenerate the patch from that tag. Check that it applies cleanly to a fresh checkout before building.
3. Review changes to the retained skills, their templates, and the startup instructions. For example, a plan should allow execution in the current session, a review should work directly on the diff, and debugging should allow a suitable check without requiring test-first development.

### Build and publish the filtered edition

1. In `build.py`, `skills` lists the nine directories copied into each package. The build stops if the upstream inventory differs from `skills` plus `excluded`. Review additions, removals, and renames individually. Keep the nine approved names as the selection and classify any new, unapproved skills under `excluded`. If an approved skill was removed or renamed, resolve that change before publishing. See the [included and excluded skills](#skills).
2. Pass the new personal version as the third argument to `build.py`, for example `python3 build.py "$build_dir/upstream" "$build_dir/result" X.Y.Z-local.1` for upstream `vX.Y.Z`. Use an empty output directory. Review the generated changes, then replace the fork’s `plugins/` tree and both marketplace manifests with the staged output.
3. Compare the **exact skill names** in each generated `skills/` directory with the Included column. Confirm both hosts package the same skill contents and the same version. Rebuild once from the recorded upstream tag and saved patch, then use the comparison commands below to verify the result against the updated fork.
4. Commit the verified packages, manifests, builder, patch, and updated README version references to `main`. Tag that commit with the new personal version, such as `vX.Y.Z-local.1`, and push the commit and tag to this fork. Verify a fresh checkout of the published tag against the staged packages before switching either app.

### Switch the Mac to the new tag

Record the current personal tag so you can roll back. If migrating from a local directory, keep a copy of that source. Update one app at a time.

- **Codex.** Run `codex plugin marketplace remove superpowers-local`. Follow the [Codex installation commands](#codex), supplying the new personal tag to `--ref`.
- **Claude Code.** Run `claude plugin marketplace remove superpowers-local --scope user`. This also uninstalls its plugin. Follow the [Claude Code installation commands](#claude-code), replacing the tag after `#` in the quoted Git URL and running the install step again.

Check that each plugin manager reports the new version as enabled. In a fresh session of each app, compare the nine names under `superpowers` with the [skills table](#skills). Verify that the Claude Code startup hook loads the customized introduction.

**Rollback.** Repeat the registration and installation steps with the previous personal tag. If the previous source was a local directory, register that directory again and reinstall the plugin.

### Reusable upgrade request

> Update `AIchemist87/superpowers-local` to the latest stable upstream release. Preserve the nine included skills, the six exclusions, and the local workflow changes. Verify both packages, publish a new tag, and pin Codex and Claude Code on my Mac to that tag.

## Reproduce or maintain the packages

From a checkout of this edition, the following builds both marketplace manifests and both installable packages in a temporary directory.

```sh
edition_root=$(git rev-parse --show-toplevel)
build_dir=$(mktemp -d)
git clone --quiet --depth 1 --branch v7.0.2 https://github.com/obra/superpowers.git "$build_dir/upstream"
git -C "$build_dir/upstream" apply --check "$edition_root/customizations.patch"
git -C "$build_dir/upstream" apply "$edition_root/customizations.patch"
python3 "$edition_root/build.py" "$build_dir/upstream" "$build_dir/result"
diff -r "$edition_root/plugins" "$build_dir/result/plugins"
diff "$edition_root/.agents/plugins/marketplace.json" "$build_dir/result/.agents/plugins/marketplace.json"
diff "$edition_root/.claude-plugin/marketplace.json" "$build_dir/result/.claude-plugin/marketplace.json"
```

Distributed under the [MIT License](LICENSE). Copyright © 2025 Jesse Vincent.
