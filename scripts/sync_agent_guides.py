"""Refresh Mendyr instruction files in sibling checkouts, or verify with --check."""
import argparse
from pathlib import Path
import subprocess

portal = Path(__file__).resolve().parents[1]
repos = {
    "mendyr-frontend": "web",
    "Mendyr-Backend": "core",
    "mendyr-mobilev1": "mobile",
    "mendyr-config-portal": "console",
}
start = "<!-- mendyr-guide:start -->"
end = "<!-- mendyr-guide:end -->"


def merge(path, block):
    original = path.read_text() if path.exists() else ""
    if start in original or end in original:
        if original.count(start) != 1 or original.count(end) != 1 or original.index(start) > original.index(end):
            raise ValueError(f"Invalid guide markers in {path}")
        left, right = original.split(start)
        return left + block + right.split(end)[1]
    if not original:
        return block + "\n"
    return original.rstrip() + "\n\n" + block + "\n"


def sync(check):
    index = (portal / "AGENTS.md").read_text()
    shared = index[index.index("## Where to start"):index.index("## Console framework instructions")]
    shared = shared.replace("](docs/repos/", "](https://github.com/Mendyr-health/mendyr-config-portal/blob/main/docs/repos/")
    targets = dict(repos)
    for checkout in portal.parent.glob("MENDYR-*/.git"):
        if checkout.parent.name.lower().startswith("mendyr-ai-powered-professional-"):
            targets[checkout.parent.name] = "assessment"
    changes = {}
    for folder, guide in targets.items():
        root = portal.parent / folder
        if not (root / ".git").exists():
            print(f"Skipping missing checkout: {root.name}")
            continue
        origin = subprocess.check_output(["git", "remote", "get-url", "origin"], cwd=root, text=True).strip()
        if origin.lower().removesuffix(".git").split("/")[-1] != folder.lower() or "Mendyr-health/" not in origin:
            raise ValueError(f"Unexpected origin for {folder}")
        source = f"mendyr-config-portal/docs/repos/{guide}.md"
        intro = f"""Use the Mendyr engineering rules for this {guide} checkout. Follow local framework and security requirements first. Identify the owner and affected clients before editing. Check the deployed backend revision and run relevant checks. Use synthetic data and keep private details out of public PRs.

Name branches category/short-task and commits and PRs type(scope): imperative summary. Keep each repo in its own Git tree. Preserve unrelated edits. Report tests and unverified behavior.

Read the root AGENTS.md for the full map and feature guidance. The canonical sources are mendyr-config-portal/AGENTS.md and {source}. When accessible, prefer the current sources over an older snapshot. To refresh, run python3 scripts/sync_agent_guides.py from the portal checkout."""
        detail = (portal / "docs/repos" / (guide + ".md")).read_text().strip()
        entry = detail.split("## Feature entry points", 1)[1].split("\n## ", 1)[0].strip()
        brief = intro + "\n\n" + detail.splitlines()[0] + "\n\n" + entry
        files = {
            "CLAUDE.md": "@AGENTS.md",
            ".github/copilot-instructions.md": brief,
            ".agents/rules/mendyr.md": brief,
            ".agent/rules/mendyr.md": brief,
        }
        if root != portal:
            files["AGENTS.md"] = intro.split("Read the root")[0] + f"Use ../mendyr-config-portal/AGENTS.md and ../{source} when readable. Prefer newer canonical instructions. Otherwise use the embedded snapshot. Refresh with python3 scripts/sync_agent_guides.py in mendyr-config-portal.\n\n" + detail + "\n\n" + shared.strip()
        for name, content in files.items():
            path = root / name
            if path.is_symlink() or root not in path.resolve().parents:
                raise ValueError(f"Unexpected instruction path: {path}")
            block = start + "\n" + content.strip() + "\n" + end
            if root == portal and name == "CLAUDE.md":
                assert "@AGENTS.md" in path.read_text()
                continue
            if root == portal and path.exists() and start not in path.read_text():
                raise ValueError(f"Review existing portal instructions: {path}")
            updated = merge(path, block)
            if name.startswith(".agent") and not updated.startswith("---"):
                updated = "---\ntrigger: always_on\n---\n" + updated
            if len(updated.encode()) > 32000:
                raise ValueError(f"Instructions too long: {path}")
            if not path.exists() or updated != path.read_text():
                changes[path] = updated
    for path, updated in changes.items():
        print(path.relative_to(portal.parent))
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(updated)
    print(f"{len(changes)} files {'out of date' if check else 'updated'}")
    return int(check and bool(changes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    raise SystemExit(sync(parser.parse_args().check))
