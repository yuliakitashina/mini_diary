#!/usr/bin/env bash
set -euo pipefail

database=$(mktemp)
trap 'rm -f -- "$database"' EXIT

mini_diary --file "$database" add 2026-12-03 "Я рада, что сдала работу." --tags учёба python
mini_diary --file "$database" find 2026-12-03
mini_diary --file "$database" mood 1
mini_diary --file "$database" tags
mini_diary --file "$database" delete 1
