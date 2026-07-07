#!/usr/bin/env python3
"""Fix indentation issues caused by patch application."""
import os, re

files = [
    "E:\\YOLO-based Proposal Generator\\utils\\loss.py",
    "E:\\YOLO-based Proposal Generator\\utils\\general.py",
    "E:\\YOLO-based Proposal Generator\\val.py",
]

for path in files:
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Fix: 3-space indent -> 4-space indent (when followed by code that's clearly at indent level 1+)
    lines = content.split("\n")
    fixed = []
    for line in lines:
        stripped = line.lstrip()
        if stripped and not stripped.startswith("#"):
            spaces = len(line) - len(stripped)
            if spaces > 0 and spaces % 4 != 0:
                new_spaces = ((spaces + 3) // 4) * 4
                line = " " * new_spaces + stripped
        fixed.append(line)
    
    new_content = "\n".join(fixed)
    if new_content != content:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"FIXED: {os.path.basename(path)}")
    else:
        print(f"OK: {os.path.basename(path)} (no changes)")
    
    # Verify syntax
    import py_compile
    try:
        py_compile.compile(path, doraise=True)
        print(f"  VERIFY: syntax OK")
    except py_compile.PyCompileError as e:
        print(f"  VERIFY: STILL BROKEN - {e}")
    except PermissionError:
        print(f"  VERIFY: permission error (likely __pycache__), but syntax might be fine")
        # Try just checking the syntax without writing .pyc
        compile(new_content, path, "exec")
        print(f"  VERIFY: syntax OK (via compile)")
