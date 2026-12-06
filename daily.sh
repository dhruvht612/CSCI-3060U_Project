#!/usr/bin/env bash
# =============================================================================
# daily.sh - runs one day of the Games Distribution System (CSCI 3060U Phase 6).
#
#   1. runs the Front End once per transaction session (stdin redirected from
#      each session file), saving each session's Daily Transaction File;
#   2. concatenates them into the Merged Daily Transaction File, ending with an
#      empty daily transaction file (a single 00 line), as the handout describes;
#   3. runs the Back End on the merged file and the day's starting files;
#   4. copies the Back End's three new files into the day's output folder.
#
# The Front End and the Back End are separate programs and only share text files.
#
# Usage:
#   ./daily.sh [-i] [-o OUT_DIR] DAY ACCOUNTS GAMES COLLECTION
#
#   DAY         a day number N (sessions read from days/dayN/session*.txt) or a
#               folder that holds session*.txt files
#   ACCOUNTS    Current User Accounts File to start the day from
#   GAMES       Available Games File to start the day from
#   COLLECTION  Games Collection File to start the day from
#   -o OUT_DIR  where to put the day's outputs (default: out/dayN, or
#               out/<folder name> when DAY is a folder)
#   -i          interactive: type one session live at the terminal instead of
#               reading the session files
#
# Outputs in OUT_DIR:
#   dtf_<session>.txt     each session's Daily Transaction File
#   fe_<session>.log      each session's Front End terminal output
#   merged_dtf.txt        the Merged Daily Transaction File
#   backend.log           the Back End's terminal output (ERROR: lines)
#   backend/new_*.txt     the Back End's output files, as written
#   currentaccounts.txt   copies of the Back End's new files: tomorrow's inputs
#   availablegames.txt
#   gamescollection.txt
#
# Environment overrides: FRONTEND (Front End executable), BACKEND (backend.py),
# PYTHON (Python 3 interpreter).
# Exits non-zero, with a message, if any step fails or an expected file is missing.
# =============================================================================
set -euo pipefail

repo_root="$(cd "$(dirname "$0")" && pwd)"
FRONTEND="${FRONTEND:-$repo_root/frontend_a/phase2/frontend}"
BACKEND="${BACKEND:-$repo_root/backend/backend.py}"
END_OF_SESSION="00                    000000.00"   # an empty daily transaction file

die() { echo "daily.sh: ERROR: $*" >&2; exit 1; }
need_file() { [ -f "$1" ] || die "$2 not found: $1"; }
usage() { sed -n '/^# Usage:/,/^#   -i /p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2; }

# ---- Arguments ----
interactive=false
out_dir=""
while getopts "io:" option; do
    case "$option" in
        i) interactive=true ;;
        o) out_dir="$OPTARG" ;;
        *) usage ;;
    esac
done
shift $((OPTIND - 1))
[ $# -eq 4 ] || usage
day="$1" accounts="$2" games="$3" collection="$4"

if [[ "$day" =~ ^[0-9]+$ ]]; then
    input_dir="$repo_root/days/day$day"
    day_name="day$day"
else
    input_dir="$day"
    day_name="$(basename "$day")"
fi
out_dir="${out_dir:-$repo_root/out/$day_name}"

# ---- Check everything exists before running anything ----
need_file "$accounts" "Current User Accounts File"
need_file "$games" "Available Games File"
need_file "$collection" "Games Collection File"
need_file "$BACKEND" "Back End"
# On Windows (Git Bash) the compiled Front End is frontend.exe
[ -x "$FRONTEND" ] || [ -x "$FRONTEND.exe" ] || \
    die "Front End not built: $FRONTEND (run: make -C frontend_a/phase2)"

if [ -z "${PYTHON:-}" ]; then
    for candidate in python3 python; do
        if "$candidate" -c 'import sys; sys.exit(sys.version_info[0] != 3)' >/dev/null 2>&1; then
            PYTHON="$candidate"
            break
        fi
    done
fi
[ -n "${PYTHON:-}" ] || die "no Python 3 interpreter found (set PYTHON=...)"

sessions=()
if ! $interactive; then
    [ -d "$input_dir" ] || die "session folder not found: $input_dir"
    # sort -V so session10 comes after session9
    while IFS= read -r session; do sessions+=("$session"); done \
        < <(find "$input_dir" -maxdepth 1 -name 'session*.txt' | sort -V)
    [ ${#sessions[@]} -gt 0 ] || die "no session*.txt files in $input_dir"
fi

# Copy the starting files in first: the Back End must not read a file it is
# also writing (weekly.sh passes in the previous day's out/ files).
mkdir -p "$out_dir/backend" "$out_dir/start"
cp "$accounts" "$out_dir/start/currentaccounts.txt"
cp "$games" "$out_dir/start/availablegames.txt"
cp "$collection" "$out_dir/start/gamescollection.txt"
accounts="$out_dir/start/currentaccounts.txt"
games="$out_dir/start/availablegames.txt"
collection="$out_dir/start/gamescollection.txt"
# The Front End appends to its transaction file, so clear last run's outputs.
rm -f "$out_dir"/dtf_*.txt "$out_dir"/fe_*.log "$out_dir/merged_dtf.txt" "$out_dir/backend.log" \
      "$out_dir"/backend/new_*.txt "$out_dir"/currentaccounts.txt "$out_dir"/availablegames.txt \
      "$out_dir"/gamescollection.txt

echo "=== $day_name: $( $interactive && echo "1 interactive session" || echo "${#sessions[@]} sessions from $input_dir")"

# ---- 1. Front End: one run per session ----
dtf_files=()
check_session() {   # check_session NAME: the session's transaction file must exist and end with 00
    local dtf="$out_dir/dtf_$1.txt"
    # A session that never logs out writes nothing: that is a bad session file.
    [ -s "$dtf" ] || die "session $1 wrote no Daily Transaction File (missing logout?)"
    [ "$(tail -n 1 "$dtf")" = "$END_OF_SESSION" ] || die "dtf_$1.txt does not end with a 00 line"
    dtf_files+=("$dtf")
    echo "  Front End  $1 -> dtf_$1.txt ($(grep -vc '^00 ' "$dtf" || true) transactions)"
}

if $interactive; then
    echo "Type one session (login ... logout), then press Ctrl-D."
    "$FRONTEND" "$accounts" "$games" "$collection" "$out_dir/dtf_interactive.txt" \
        || die "Front End failed on the interactive session"
    check_session interactive
else
    for session in "${sessions[@]}"; do
        name="$(basename "$session" .txt)"
        "$FRONTEND" "$accounts" "$games" "$collection" "$out_dir/dtf_$name.txt" \
            < "$session" > "$out_dir/fe_$name.log" 2>&1 \
            || die "Front End failed on $session (see $out_dir/fe_$name.log)"
        check_session "$name"
    done
fi

# ---- 2. Merged Daily Transaction File ----
# Every session's file as written (each ends with its own 00 line), then one
# empty daily transaction file: a lone 00 line marks the end of the merged file.
merged="$out_dir/merged_dtf.txt"
{ cat "${dtf_files[@]}"; echo "$END_OF_SESSION"; } > "$merged"
echo "  Merged     ${#dtf_files[@]} files -> merged_dtf.txt ($(wc -l < "$merged") lines)"

# ---- 3. Back End ----
set +e
"$PYTHON" "$BACKEND" "$accounts" "$games" "$collection" "$merged" \
    "$out_dir/backend/new_accounts.txt" "$out_dir/backend/new_games.txt" \
    "$out_dir/backend/new_collection.txt" > "$out_dir/backend.log" 2>&1
backend_status=$?
set -e
cat "$out_dir/backend.log"
[ $backend_status -eq 0 ] || die "Back End failed (exit $backend_status), see $out_dir/backend.log"

# ---- 4. Copy the new files into the day's output folder ----
for pair in new_accounts.txt:currentaccounts.txt new_games.txt:availablegames.txt \
            new_collection.txt:gamescollection.txt; do
    from="$out_dir/backend/${pair%%:*}"
    to="$out_dir/${pair##*:}"
    need_file "$from" "Back End output"
    [ "$(tail -n 1 "$from" | cut -c1-4)" = "END " ] || die "$from does not end with an END line"
    cp "$from" "$to"
done
echo "  Back End   $(grep -c '^ERROR' "$out_dir/backend.log" || true) failed constraints;" \
     "new files in $out_dir"
