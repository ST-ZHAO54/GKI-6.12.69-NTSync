#!/usr/bin/env python3
"""Export init_ipc_ns / put_ipc_ns so rust_binder.ko links when CONFIG_IPC_NS=y."""

import os
import sys
from typing import NoReturn


def die(msg: str) -> NoReturn:
    sys.exit(f"ERROR: {msg}")


def find_definition(text: str, signature: str) -> int:
    start = text.find(signature)
    if start < 0:
        die(f"signature not found: {signature}")
    brace = text.find("{", start)
    if brace < 0:
        die(f"opening brace not found for {signature}")
    i, depth = brace + 1, 1
    while i < len(text) and depth:
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
        i += 1
    if depth:
        die(f"unbalanced braces for {signature}")
    return i


def export_after(path: str, anchor: str, export: str, is_struct: bool) -> None:
    src = open(path, encoding="utf-8").read()
    if export in src:
        print(f"  {os.path.basename(path)}: {export} already present")
        return
    end = find_definition(src, anchor)
    if is_struct:
        j = end
        if j < len(src) and src[j] == ";":
            j += 1
        src = src[:j] + "\n" + export + src[j:]
    else:
        src = src[:end] + "\n" + export + src[end:]
    open(path, "w", encoding="utf-8").write(src)
    print(f"  {os.path.basename(path)}: added {export}")


def main() -> None:
    if len(sys.argv) != 2:
        die("usage: binder_ipc_ns_exports.py <kernel/common>")
    root = sys.argv[1].rstrip("/")
    print(f"[+] rust_binder ipc_ns exports: {root}")
    export_after(
        os.path.join(root, "ipc/msgutil.c"),
        "struct ipc_namespace init_ipc_ns = {",
        "EXPORT_SYMBOL_GPL(init_ipc_ns);",
        is_struct=True,
    )
    export_after(
        os.path.join(root, "ipc/namespace.c"),
        "void put_ipc_ns(struct ipc_namespace *ns)",
        "EXPORT_SYMBOL_GPL(put_ipc_ns);",
        is_struct=False,
    )
    for rel, needle in (
        ("ipc/msgutil.c", "EXPORT_SYMBOL_GPL(init_ipc_ns);"),
        ("ipc/namespace.c", "EXPORT_SYMBOL_GPL(put_ipc_ns);"),
    ):
        if needle not in open(os.path.join(root, rel), encoding="utf-8").read():
            die(f"{rel}: {needle} missing after write")
    print("[+] exports verified")


if __name__ == "__main__":
    main()
