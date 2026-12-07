"""Package a patched upstream checkout for Codex and Claude Code."""
import json
import shutil
import sys
from pathlib import Path

skills = (
    "brainstorming", "diagnosing-superpowers", "receiving-code-review",
    "requesting-code-review", "systematic-debugging", "using-superpowers",
    "verification-before-completion", "writing-plans", "writing-skills",
)
excluded = {
    "executing-plans", "using-git-worktrees", "finishing-a-development-branch",
    "dispatching-parallel-agents", "subagent-driven-development", "test-driven-development",
}
source, dest = map(Path, sys.argv[1:])
upstream_skills = {p.parent.name for p in (source/"skills").glob("*/SKILL.md")}
if upstream_skills != set(skills) | excluded:
    sys.exit("Review the changed upstream skill inventory before packaging.")
description = "Brainstorming, planning, debugging, code review and verification in the current session."
version = "7.0.2-local.2"
def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+"\n")
for host in ("codex", "claude"):
    plugin = dest/"plugins"/host/"superpowers"
    plugin.mkdir(parents=True)
    for name in skills:
        shutil.copytree(source/"skills"/name, plugin/"skills"/name)
    for f in (plugin/"skills/using-superpowers/references").glob("*-tools.md"):
        if f.name not in ("codex-tools.md","claude-code-tools.md"):
            f.unlink()
    shutil.copy2(source/"LICENSE",plugin/"LICENSE")
    manifest_path=Path("."+host+"-plugin/plugin.json")
    manifest=json.loads((source/manifest_path).read_text())
    manifest.update(version=version,description=description,keywords=["skills","debugging","planning","code-review"])
    if host=="codex":
        shutil.copytree(source/"assets",plugin/"assets")
        manifest["interface"].update(shortDescription="Planning, debugging, review and verification",longDescription=description)
        entry={"name":"superpowers","source":{"source":"local","path":"./plugins/codex/superpowers"},"policy":{"installation":"AVAILABLE","authentication":"ON_INSTALL"},"category":"Developer Tools"}
        write(dest/".agents/plugins/marketplace.json",{"name":"superpowers-local","plugins":[entry]})
    else:
        (plugin/"hooks").mkdir()
        for fn in ("hooks.json","session-start","run-hook.cmd"):
            shutil.copy2(source/"hooks"/fn,plugin/"hooks"/fn)
        entry={"name":"superpowers","source":"./plugins/claude/superpowers","version":version,"description":description}
        write(dest/".claude-plugin/marketplace.json",{"name":"superpowers-local","metadata":{"description":"Local Superpowers skills for this Mac."},"owner":{"name":"Local user"},"plugins":[entry]})
    write(plugin/manifest_path,manifest)
