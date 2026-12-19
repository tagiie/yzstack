"""Local-only Java checks. Run from a standard Maven module, Python 3.9+."""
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
        name = Path(f.attrib["name"]).resolve().relative_to(Path.cwd()).as_posix()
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
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--base", help="commit or ref to compare against")
    g.add_argument("--all", action="store_true")
    p.add_argument("--reports-only", action="store_true", help="filter existing reports only")
    args = p.parse_args()
    if not SRC.is_dir() or not Path("pom.xml").is_file():
        raise ValueError("Run from a module with pom.xml and src/main/java")
    changed = changes(args.base)
    if not changed:
        print("No added or modified Java lines in scope. Analysis skipped.")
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
