#!/usr/bin/env bash
# Check the index against the triggering revision, both before commit and before push.
set -euo pipefail

base="${1:?provide base commit}"
git diff --cached --quiet "$base" -- . ':(exclude)Casks/*.rb'
git diff --cached --no-ext-diff --no-color --unified=0 "$base" -- Casks |
  awk '
    /^\+\+\+ b\/Casks\/[a-z0-9][a-z0-9-]*\.rb$/ { next }
    /^\+  version "[0-9]+\.[0-9]+\.[0-9]+"$/ { versions++; next }
    /^\+  sha256 "[0-9a-f]+"$/ && length($0) == 76 { hashes++; next }
    /^\+/ { invalid = 1 }
    END {
      if (invalid || !versions || versions != hashes) {
        print "Only version and SHA-256 changes may be published." > "/dev/stderr"
        exit 1
      }
    }
  '
