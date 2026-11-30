#!/usr/bin/env python3
"""Keep the local course folder identical to what is being published (owner rule, 30 Nov 2026).

When courseware is built or pushed from anywhere other than the course folder itself (a local working copy
outside iCloud, a scratch clone), the owner's course folder under "Tertiary Infotech/Tertiary WSQ Projects" or
"Tertiary Non-WSQ Projects" falls behind: GitHub showed deck v7.0 while Finder still showed v6.2
(TGS-2026065050). This script finds the course folder by the course code and brings it level.

    sync_course_folder.py --from <build repo> --check     report differences; exit 1 if the course folder is behind
    sync_course_folder.py --from <build repo> --apply     archive superseded files in the course folder, copy the
                                                          current ones in, sync .git when safe; never deletes
    sync_course_folder.py --from <build repo> --to <course repo> ...   name the course folder explicitly

Synced: courseware/ (deck, LP, LG, FG, AP, CHANGELOG, slide map, assets), assessment/ (papers, keys,
trainer-solutions), labs/ or activities/, build/ (builders), README.md, screenshot.png, .gitignore, QA reports.
A versioned file in the course folder that the build has replaced (same name apart from its -vN / vN.N label)
moves to that folder's archive/; a lab folder the build no longer has moves to archive/labs-<date>/.
It then checks the course folder against GitHub (owner rule, 30 Nov 2026: "always make the local copy and GitHub
in sync"): its HEAD must equal origin's branch and no published (tracked) file may carry uncommitted changes.
--apply fast-forwards a clean folder that is behind GitHub; it never commits. Uncommitted public changes or a
commit GitHub lacks are reported (exit 1): publish them with /github-push-course.
    sync_course_folder.py --github <course repo>      the GitHub check alone
If --from already IS the course folder, the copy step is a no-op and only the GitHub check runs.
Called automatically by gdrive-push/gdrive_push.py before any upload.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

ROOTS = [Path.home() / "Documents/Supporting Document/Tertiary Infotech/Tertiary WSQ Projects",
         Path.home() / "Documents/Supporting Document/Tertiary Infotech/Tertiary Non-WSQ Projects"]
CODE_RE = re.compile(r"\b(TGS-\d{10}|C\d{2,5})\b")
VER_RE = re.compile(r"([ _-]v?\d+(?:\.\d+)?)(?=(?: \(moved [^)]*\))?\.[A-Za-z0-9]+$)", re.I)
SKIP_DIRS = {"archive", ".git", "__pycache__", "node_modules", ".venv", "venv", "outputs", "lg_figs", "out", ".DS_Store"}
TOP_FILES = ["README.md", "screenshot.png", ".gitignore"]
TREES = ["courseware", "assessment", "labs", "activities", "build", "prompts", "docs"]
TODAY = _dt.date.today().isoformat()


def course_code(repo: Path) -> str | None:
    names = [p.name for sub in ("courseware", "courseware/courseware") for p in (repo / sub).glob("*")
             if p.suffix.lower() in (".pptx", ".pdf", ".docx")]
    names.append(repo.name)
    names.append(repo.parent.name)
    for n in names:
        m = CODE_RE.search(n)
        if m:
            return m.group(1)
    return None


def find_course_repo(code: str) -> Path | None:
    for root in ROOTS:
        if not root.is_dir():
            continue
        for d in sorted(root.iterdir()):
            if d.is_dir() and (d.name == code or d.name.startswith(code + "-") or d.name.startswith(code + " ")):
                for cand in (d / "courseware", d):
                    if (cand / ".git").exists() or (cand / "courseware").is_dir() or (cand / "labs").is_dir():
                        return cand
                return d
    return None


def md5(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def same(src: Path, dst: Path) -> bool:
    if not dst.exists():
        return False
    s, d = src.stat(), dst.stat()
    if s.st_size != d.st_size:
        return False
    if int(d.st_mtime) >= int(s.st_mtime):
        return True                      # copied with mtime preserved: avoid reading (and downloading) iCloud files
    return md5(src) == md5(dst)


def walk(base: Path):
    for r, ds, fs in os.walk(base):
        ds[:] = [x for x in ds if x not in SKIP_DIRS and not x.startswith(".")]
        for f in fs:
            if f == ".DS_Store" or f.startswith("~$"):
                continue
            yield Path(r) / f


def stem(name: str) -> str:
    return VER_RE.sub("", name).lower()


def plan(src: Path, dst: Path):
    copy, archive = [], []
    files = [src / f for f in TOP_FILES if (src / f).exists()]
    for t in TREES:
        if (src / t).is_dir():
            files += list(walk(src / t))
    qa = src / "QA"
    files += [p for p in qa.glob("QA-REPORT-*.md")] if qa.is_dir() else []
    for f in files:
        rel = f.relative_to(src)
        if not same(f, dst / rel):
            copy.append(rel)
    # superseded versioned files: same stem in the same folder, a version the build no longer has
    for folder in {r.parent for r in copy}:
        sdir, ddir = src / folder, dst / folder
        if not ddir.is_dir() or folder.parts[:1] == ("build",):
            continue
        current = {p.name for p in sdir.iterdir() if p.is_file()}
        stems = {stem(n) for n in current}
        for p in ddir.iterdir():
            if p.is_file() and p.name not in current and VER_RE.search(p.name) and stem(p.name) in stems:
                archive.append(p.relative_to(dst))
    # lab/activity folders the build retired
    for t in ("labs", "activities"):
        if (src / t).is_dir() and (dst / t).is_dir():
            keep = {p.name for p in (src / t).iterdir()}
            for p in (dst / t).iterdir():
                if p.is_dir() and p.name not in keep and p.name not in SKIP_DIRS and not p.name.startswith("."):
                    archive.append(p.relative_to(dst))
    return copy, sorted(set(archive))


def git_head(repo: Path) -> str | None:
    if not (repo / ".git").exists():
        return None
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or None


def unhide(p: Path):
    try:
        st = p.stat()
        if st.st_flags & stat.UF_HIDDEN:
            os.chflags(p, st.st_flags & ~stat.UF_HIDDEN)
        if p.is_file() and not (st.st_mode & stat.S_IROTH):
            os.chmod(p, 0o644)
    except (OSError, AttributeError):
        pass


def apply(src: Path, dst: Path, copy, archive):
    for rel in archive:
        p = dst / rel
        if rel.parts[0] in ("labs", "activities") and p.is_dir():
            target = dst / "archive" / f"{rel.parts[0]}-{TODAY}" / p.name
        else:
            target = p.parent / "archive" / p.name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            target = target.with_name(f"{target.stem} (moved {TODAY}){target.suffix}")
        shutil.move(str(p), str(target))
        print(f"  archived  {rel}  ->  {target.relative_to(dst)}")
    for rel in copy:
        d = dst / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / rel, d)
        unhide(d)
    print(f"  copied    {len(copy)} file(s)")
    hs, hd = git_head(src), git_head(dst)
    if hs and hd and hs != hd:
        dirty = subprocess.run(["git", "-C", str(dst), "status", "--porcelain", "-uno"], capture_output=True, text=True).stdout
        same_origin = (subprocess.run(["git", "-C", str(src), "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
                       == subprocess.run(["git", "-C", str(dst), "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip())
        if same_origin:
            subprocess.run(["rsync", "-a", "--delete", f"{src}/.git/", f"{dst}/.git/"], check=True)
            print(f"  git       {hd[:7]} -> {hs[:7]} (course folder now on the published commit)"
                  + ("; it had uncommitted tracked changes, now shown against the new commit" if dirty else ""))
        else:
            print("  git       different origins: .git left alone")


def github_check(repo: Path, apply_: bool = False) -> bool:
    """True when the course folder's git HEAD equals GitHub's branch and no tracked file has uncommitted changes."""
    if not (repo / ".git").exists():
        print("  github    no git repository in the course folder: nothing to compare")
        return True
    g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    branch = g("rev-parse", "--abbrev-ref", "HEAD").stdout.strip() or "main"
    remote = g("ls-remote", "origin", f"refs/heads/{branch}").stdout.split()
    if not remote:
        print(f"  github    WARNING: could not read origin/{branch} (offline or no remote): not verified")
        return True
    rsha, head = remote[0], g("rev-parse", "HEAD").stdout.strip()
    dirty = [l[3:] for l in g("status", "--porcelain", "-uno").stdout.splitlines() if l.strip()]
    if rsha != head and apply_ and not dirty:
        g("fetch", "-q", "origin", branch)
        if g("merge-base", "--is-ancestor", "HEAD", rsha).returncode == 0:
            g("merge", "-q", "--ff-only", rsha)
            head = g("rev-parse", "HEAD").stdout.strip()
            print(f"  github    fast-forwarded the course folder to origin/{branch} {rsha[:7]}")
    ok = rsha == head and not dirty
    if rsha != head:
        ahead = g("merge-base", "--is-ancestor", rsha, "HEAD").returncode == 0
        print(f"  github    course folder {head[:7]} vs GitHub {rsha[:7]}: "
              + ("local commits not on GitHub; run /github-push-course" if ahead else "behind or diverged"))
    if dirty:
        print(f"  github    {len(dirty)} published file(s) changed but not on GitHub: " + ", ".join(dirty[:6])
              + (" ..." if len(dirty) > 6 else "") + "; run /github-push-course")
    if ok:
        print(f"  github    in sync with origin/{branch} ({head[:7]})")
    return ok


def main():
    a = sys.argv[1:]
    if not a or "-h" in a or "--help" in a or ("--from" not in a and "--github" not in a):
        print(__doc__)
        return 0
    if "--github" in a:
        return 0 if github_check(Path(a[a.index("--github") + 1]).expanduser().resolve(), "--apply" in a) else 1
    src = Path(a[a.index("--from") + 1]).expanduser().resolve()
    code = course_code(src)
    dst = Path(a[a.index("--to") + 1]).expanduser().resolve() if "--to" in a else (find_course_repo(code) if code else None)
    if dst is None:
        print(f"sync_course_folder: no course folder found for {code or src.name} under the Tertiary project folders; nothing synced")
        return 0
    dst = dst.resolve()
    if dst == src:
        print(f"sync_course_folder: building in the course folder itself ({dst}): in place, nothing to copy")
        return 0 if github_check(dst, "--apply" in a) else 1
    copy, archive = plan(src, dst)
    hs, hd = git_head(src), git_head(dst)
    behind = bool(copy or archive or (hs and hd and hs != hd))
    print(f"sync_course_folder: {code}  build {src}  ->  course folder {dst}")
    print(f"  {len(copy)} file(s) new or changed, {len(archive)} superseded item(s) to archive"
          + (f", git {hd[:7] if hd else '-'} vs {hs[:7]}" if hs and hs != hd else ""))
    for rel in copy[:15]:
        print(f"    {'update' if (dst / rel).exists() else 'add   '}  {rel}")
    if len(copy) > 15:
        print(f"    ... and {len(copy) - 15} more")
    for rel in archive:
        print(f"    archive {rel}")
    if "--apply" in a:
        if behind:
            apply(src, dst, copy, archive)
            again, arch2 = plan(src, dst)
            if again or arch2:
                print(f"sync_course_folder: FAIL, {len(again)} file(s) still differ after the copy")
                return 1
        print("sync_course_folder: course folder is current")
        return 0 if github_check(dst, True) else 1
    if behind:
        print("sync_course_folder: BEHIND. Run with --apply before publishing.")
        return 1
    print("sync_course_folder: course folder is current")
    return 0 if github_check(dst) else 1


if __name__ == "__main__":
    sys.exit(main())
