#!/usr/bin/env python3
"""MEESA test runner - run da sacred tests!

Usage:
    python run_tests.py            run tests/ suite + examples/ smoke check
    python run_tests.py -v         da verbose way

Every tests/NN_name.mesa gets run and its stdout compared wiv
tests/NN_name.expected.  Every examples/*.mesa must also exit 0.
"""

import glob
import os
import subprocess
import sys

TIMEOUT = 30


def norm(text):
    return text.replace("\r\n", "\n").strip()


# only tings da runner knows as interpreter flags ride BEFORE da program
# file - everything else (even --lookalikes) is da program's own argv
RUNNER_FLAGS = ("--check", "--trace", "--format", "--lint",
                "--phonetic", "--gungan", "--repl")


def run_one(path, args=()):
    # only LEADING runner flags ride before da program file - once a
    # non-flag shows up, everything else belongs to da program as argv
    # (jus' like meesa.py promises), even --lookalikes like --gungan
    flags = []
    rest = list(args)
    while rest and rest[0] in RUNNER_FLAGS:
        flags.append(rest.pop(0))
    return subprocess.run(
        [sys.executable, "meesa.py", *flags, path, *rest],
        capture_output=True, text=True, timeout=TIMEOUT)


def main():
    verbose = "-v" in sys.argv or "--verbose" in sys.argv
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)

    fails = 0
    passed = 0

    # --- da tests/ suite: expected-output comparison -------------------
    cases = sorted(glob.glob("tests/*.mesa"))
    for case in cases:
        base = os.path.splitext(case)[0]
        exp_path = base + ".expected"
        if not os.path.exists(exp_path):
            continue    # helper lib, not a standalone test
        name = os.path.basename(case)
        want = norm(open(exp_path, encoding="utf-8").read())
        args = ()
        args_path = base + ".args"
        if os.path.exists(args_path):
            with open(args_path, encoding="utf-8") as f:
                args = f.read().split()
        try:
            r = run_one(case, args)
        except subprocess.TimeoutExpired:
            fails += 1
            print("FAIL  " + name + "  (timed out!)")
            continue
        got = norm(r.stdout)
        if got == want and r.returncode == 0:
            passed += 1
            print("PASS  " + name)
            if verbose and got:
                for line in got.splitlines():
                    print("        | " + line)
        else:
            fails += 1
            print("FAIL  " + name)
            print("   want: " + repr(want[:300]))
            print("   got:  " + repr(got[:300]))
            if r.stderr.strip():
                print("   stderr: " + r.stderr.strip()[:300])

    # --- examples/ smoke check: must parse + exit 0 ---------------------
    for case in sorted(glob.glob("examples/*.mesa")):
        name = os.path.basename(case)
        if name == "todo.mesa":
            continue  # interactive checklist - waits for input forever
        try:
            r = run_one(case)
        except subprocess.TimeoutExpired:
            fails += 1
            print("FAIL  example " + name + "  (timed out!)")
            continue
        if r.returncode == 0:
            passed += 1
            if verbose:
                print("PASS  example " + name)
        else:
            fails += 1
            print("FAIL  example " + name)
            if r.stderr.strip():
                print("   stderr: " + r.stderr.strip()[:300])

    total = passed + fails
    print("\n" + str(passed) + "/" + str(total) + " passed"
          + (", " + str(fails) + " FAILED - Exsceezme!" if fails else " - zoom zoom!"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
