#!/usr/bin/env bash
# Publish the committed site to HostGator. Sends index.html and assets/ from the last commit
# (not the working folder) and deletes nothing on the server. Needs the "hostgator-drewlawton"
# entry in ~/.ssh/config, and Python.
#
# Cache-busting: the copy that is sent has a fingerprint added to every link to a file under
# /assets/ (stamp.py), so visitors get changed files without a hard refresh. The first time, the
# server's .htaccess also gains the rules in server/cache-rules.htaccess, which make browsers
# check the page for a new version on every visit.
set -euo pipefail
cd "$(dirname "$0")"
DEST="public_html/mysticsparkmedia.com"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git archive --format=tar HEAD index.html assets | tar -x -C "$tmp"
python stamp.py "$tmp"
git show HEAD:server/cache-rules.htaccess > "$tmp/.htcache-rules"

# top-level names, not ".", so the site folder's own permissions on the server are left alone
(cd "$tmp" && tar -c -- * .htcache-rules) | ssh -o BatchMode=yes hostgator-drewlawton "
  cd ~/$DEST && tar -xf - &&
  { grep -q 'BEGIN site cache rules' .htaccess 2>/dev/null || cat .htcache-rules >> .htaccess; } &&
  rm -f .htcache-rules"

echo "Published $(git log --oneline -1)"
