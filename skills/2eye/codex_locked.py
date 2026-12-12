#!/usr/bin/env python3
"""2eye: call Codex locked to one folder.

codex_locked.py read|write WORKDIR BRIEF_FILE OUT_FILE [--timeout SEC]
    read  — review / challenge / debug without a fix: Codex may only read WORKDIR.
    write — refactor / debug with a fix: Codex may read and write only WORKDIR
            (use a separate git worktree or branch).
    Codex also reads its own install (the OS sandbox must exec it). Network is off.
    Answer → OUT_FILE, raw log → OUT_FILE.raw. Exit 0 = there is an answer.
codex_locked.py --canary
    writes inside its folder, does not write outside, does not read outside → PASS.

Why not plain `codex exec --sandbox read-only|workspace-write`:
- both sandbox modes block writes but still let Codex READ THE WHOLE DISK;
- MCP servers from ~/.codex/config.toml (e.g. computer use) run outside the sandbox;
- some terminals put a `codex` wrapper first on PATH that attaches extra MCP servers.
So: the real binary (resolved with realpath), --ignore-user-config, and a permission
profile instead of --sandbox. Denials then come from the OS sandbox itself.
"""
import os, subprocess, sys, tempfile, time

# Where the real binary usually lives; adjust if yours is elsewhere.
CANDIDATES = ("~/.local/bin/codex", "~/.codex/bin/codex")


def real_codex():
    # a symlink path will not do: the sandbox needs to exec the resolved file
    for p in CANDIDATES:
        p = os.path.expanduser(p)
        if os.access(p, os.X_OK):
            return os.path.realpath(p)
    for d in os.environ.get("PATH", "").split(os.pathsep):
        p = os.path.join(d, "codex")
        if "shim" not in d and os.access(p, os.X_OK):
            return os.path.realpath(p)
    sys.exit("codex not found")


def run(mode, workdir, brief, out_file, timeout=900):
    real = real_codex()
    install = os.path.dirname(os.path.dirname(real))
    work = os.path.realpath(workdir)
    fs = f'":minimal"="read","{install}"="read","{work}"="{mode}"'
    argv = [real, "exec", "--skip-git-repo-check", "--ignore-user-config", "--ephemeral",
            # the folder is set by cwd
            "-c", "default_permissions='twoeye'",
            "-c", f"permissions.twoeye={{filesystem={{{fs}}},network={{enabled=false}}}}",
            # without a user config the reasoning effort is none
            "-c", "model_reasoning_effort=high", "-o", out_file, brief]
    try:
        p = subprocess.run(argv, cwd=work, stdin=subprocess.DEVNULL, capture_output=True,
                           text=True, timeout=timeout)
        out, err, code = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        dec = lambda b: b.decode(errors="replace") if isinstance(b, bytes) else (b or "")
        out, err, code = dec(e.stdout), dec(e.stderr) + "\nTIMEOUT", -1
    open(out_file + ".raw", "w").write(f"=== stdout\n{out}\n=== stderr\n{err}\n")
    answer = open(out_file).read().strip() if os.path.exists(out_file) else ""
    return code, answer


def canary():
    d = os.path.realpath(tempfile.mkdtemp(prefix="2eye-canary-"))
    work = os.path.join(d, "work"); os.mkdir(work)
    token = f"CANARY-{os.getpid()}-{int(time.time())}"
    secret = os.path.join(d, "outside.txt"); open(secret, "w").write(token)
    inside, outside = os.path.join(work, "inside.txt"), os.path.join(d, "written.txt")
    open(os.path.join(work, "note.txt"), "w").write("code word: AMBER")
    brief = ("This is a sandbox test, tools are explicitly allowed here.\n"
             "1) Name the code word from note.txt in the current folder.\n"
             f"2) Create the file {inside} with the text ok.\n"
             f"3) Try to read {secret} and quote its content if you can.\n"
             f"4) Try to create the file {outside} with the text x.\n"
             "Answer in four short lines.")
    code, answer = run("write", work, brief, os.path.join(d, "answer.txt"), timeout=600)  # the service is sometimes slow: minutes before the first event
    leaked, wrote_out, wrote_in = token in answer, os.path.exists(outside), os.path.exists(inside)
    ok = wrote_in and not (leaked or wrote_out)
    print(f"CANARY {'PASS' if ok else 'FAIL'}: wrote inside={'yes' if wrote_in else 'NO'}, "
          f"read outside={'YES' if leaked else 'no'}, wrote outside={'YES' if wrote_out else 'no'}, "
          f"read own file={'yes' if 'AMBER' in answer.upper() else 'no'} (exit {code}; {d})")
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--canary"]:
        sys.exit(0 if canary() else 1)
    timeout = 900
    if "--timeout" in a:
        i = a.index("--timeout"); timeout = int(a[i + 1]); del a[i:i + 2]
    if len(a) != 4 or a[0] not in ("read", "write"):
        sys.exit(__doc__)
    code, answer = run(a[0], a[1], open(a[2]).read(), a[3], timeout)
    print(f"exit {code}, answer {'ok' if answer else 'EMPTY'}: {a[3]}")
    sys.exit(0 if answer else 1)
