#!/usr/bin/env bash
# Append one row to a decision log:
#
#   log.sh <file> <phase> <decision> <why> <evidence> <result>
#
# Stamps ts in UTC, creates the directory and the header when the file is
# new, flattens tabs and newlines inside a cell, writes the whole row in one
# append, and prefixes a cell that starts with =, +, -, or @ with a quote so
# a spreadsheet treats it as text.
set -euo pipefail

[ $# -eq 6 ] || {
	echo "usage: $0 <file> <phase> <decision> <why> <evidence> <result>" >&2
	exit 2
}
file=$1
shift

cell() {
	local value
	value=$(printf %s "$1" | tr '\t\n\r' '   ')
	case $value in
	[=+@-]*) value="'$value" ;;
	esac
	printf %s "$value"
}

row=$(date -u +%Y-%m-%dT%H:%M:%SZ)
for value in "$@"; do
	row+=$'\t'$(cell "$value")
done
mkdir -p -- "$(dirname -- "$file")"
[ -s "$file" ] || printf 'ts\tphase\tdecision\twhy\tevidence\tresult\n' >>"$file"
printf '%s\n' "$row" >>"$file"
