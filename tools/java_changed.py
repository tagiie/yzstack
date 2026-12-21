"""Git/Gerrit Java checks. Run from a standard Maven module, Python 3.9+."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET

SRC = Path("src/main/java")
TARGET = Path("target")


def git(*args):
    return subprocess.check_output(["git", *args]).decode("utf-8", "surrogateescape")


def changes(base):
    if git("ls-files", "-u", "--", str(SRC)):
        raise ValueError("Resolve Git conflicts first")
    if base:
        base = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()
    changed = {}
    if not base:
        paths = git("ls-files","-z","--cached","--others","--exclude-standard","--",str(SRC))
        return {s: None for s in paths.split("\0") if s.endswith(".java") and Path(s).is_file()}
    new = git("ls-files","-z","--others","--exclude-standard","--",str(SRC))
    added = git("diff","--relative","--no-renames","--name-only","-z","--diff-filter=A",base,"--",str(SRC))
    for name in (new+added).split("\0"):
        if name.endswith(".java") and Path(name).is_file():
            changed[name] = None
    modified = git("diff","--relative","--no-renames","--name-only","-z","--diff-filter=M",base,"--",str(SRC))
    for name in modified.split("\0"):
        if not name.endswith(".java") or not Path(name).is_file():
            continue
        diff = git("diff", "--no-ext-diff", "--no-textconv", "-U0", base, "--", name)
        hunks = [(int(n), int(size or 1)) for n,size in
                 re.findall(r"^@@ -[0-9,]+ \+(\d+)(?:,(\d+))? @@", diff, re.M)]
        if not hunks and "Binary files" in diff:
            raise ValueError("Cannot inspect binary diff: " + name)
        if any(size for _,size in hunks):
            changed[name] = hunks
    return changed


def findings(changed, cs, sb):
    def report(path, line, message):
        if path not in changed:
            return
        ranges = changed[path]
        if ranges is None or any(n <= line < n+size for n,size in ranges):
            yield f"{path}:{line or '?'} {message}"

    for f in cs.findall("file"):
        path = Path(f.attrib["name"]).resolve()
        if not path.is_relative_to(Path.cwd().resolve()):
            continue
        name = path.relative_to(Path.cwd().resolve()).as_posix()
        for e in f.findall("error"):
            yield from report(name, int(e.get("line","0")), "Checkstyle "+e.get("message",""))
    for bug in sb.findall("BugInstance"):
        locations = bug.findall("SourceLine")
        if not locations:
            locations = bug.findall(".//SourceLine")
        if not locations:
            continue
        loc = next((x for x in locations if x.get("primary")=="true"), locations[0])
        source = loc.get("sourcepath")
        if source:
            name = (SRC/source.replace("\\","/")).as_posix()
            yield from report(name, int(loc.get("start","0")), "SpotBugs "+bug.attrib["type"])


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group()
    g.add_argument("--base", help="commit or ref to compare against")
    g.add_argument("--all", action="store_true")
    p.add_argument("--reports-only", action="store_true", help="filter existing reports only")
    p.add_argument("--list-only", action="store_true", help="show scope without Maven or XML")
    args = p.parse_args()
    if not SRC.is_dir() or not Path("pom.xml").is_file():
        raise ValueError("Run from a module with pom.xml and src/main/java")
    changed = changes(None if args.all else (args.base or "HEAD"))
    if not changed:
        print("No added or modified Java lines in scope. Analysis skipped.")
        return 0
    for name, ranges in sorted(changed.items()):
        lines = "whole file" if ranges is None else ", ".join(
            str(n) if size == 1 else f"{n}-{n+size-1}" for n, size in ranges if size)
        print(f"{name}: {lines}")
    if args.list_only:
        print("Scope only. No analysis performed.")
        return 0
    files = [TARGET/"checkstyle-result.xml", TARGET/"spotbugsXml.xml"]
    if not args.reports_only:
        mvn = shutil.which("mvn")
        if not mvn:
            raise ValueError("Maven not on PATH")
        cmd = [mvn,"-B","compile",
               "org.apache.maven.plugins:maven-checkstyle-plugin:3.6.0:checkstyle",
               "com.github.spotbugs:spotbugs-maven-plugin:4.10.5.0:spotbugs",
               "-Dcheckstyle.config.location=google_checks.xml",
               "-Dcheckstyle.output.format=xml","-Dspotbugs.xmlOutput=true"]
        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as log:
            print("Local Maven log:", log.name)
            start = time.time()
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
        if any(f.stat().st_mtime < start-1 for f in files):
            raise ValueError("Stale report. Check Maven log.")
    else:
        print("Existing reports only. Freshness NOT verified.")
    cs,sb = [ET.parse(f).getroot() for f in files]
    if cs.tag!="checkstyle" or sb.tag!="BugCollection" or not cs.findall("file"):
        raise ValueError("Missing or invalid analysis results")
    covered = {Path(f.attrib["name"]).resolve() for f in cs.findall("file")}
    if any(Path(name).resolve() not in covered for name in changed):
        raise ValueError("Checkstyle report missing in-scope files. Verify module and report.")
    errors = sb.find("Errors")
    if errors is not None and (len(errors) or int(errors.get("errors","0"))):
        raise ValueError("SpotBugs analysis incomplete. Inspect XML.")
    if not sb.findall(".//ClassStats") and not sb.findall("BugInstance"):
        raise ValueError("Cannot confirm SpotBugs examined classes. Inspect XML.")
    issues = list(findings(changed,cs,sb))
    for item in issues:
        print(item)
    print("In-scope findings:",len(issues))
    return int(bool(issues))


if __name__=="__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, subprocess.CalledProcessError, ET.ParseError, KeyError) as e:
        print("CHECK INCOMPLETE:",e)
        raise SystemExit(2)
