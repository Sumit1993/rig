#!/bin/bash
# Sourced by the hook suites that build a private PATH. Git Bash with native symlinks enforced
# (MSYS=winsymlinks:nativestrict, no symlink privilege) refuses ln -s, which left PATH without bash.
link_or_copy() { ln -s "$1" "$2" 2>/dev/null || cp "$1" "$2" 2>/dev/null; }
