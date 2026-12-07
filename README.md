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

## Manual upgrades

To change the pinned version or migrate an existing marketplace of the same name, keep a copy of the current source and record its tag or directory. Verify the new tag, then replace the marketplace registration in each client you use. Removing this marketplace in Claude Code also uninstalls its plugin, so complete the install step again.

```sh
codex plugin marketplace remove superpowers-local
# Repeat the Codex add and install commands above with the selected tag.
```

```sh
claude plugin marketplace remove superpowers-local --scope user
# Repeat the Claude Code add and install commands above with the selected tag.
```

To restore a previous release, register its tag again and reinstall. A previous local source can also be registered by directory.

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

For a new upstream release, reconcile `customizations.patch` against that release, review its skill inventory and retained workflow instructions, and update the package version in `build.py`. Rebuild, verify the packages in both hosts, commit the updated packages and manifests, and publish a new tag. Existing tag pins continue to identify their original releases.

Distributed under the [MIT License](LICENSE). Copyright © 2025 Jesse Vincent.
