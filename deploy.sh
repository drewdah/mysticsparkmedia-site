#!/usr/bin/env bash
# Publishes the last commit's site files to HostGator. Deletes nothing on the server.
set -euo pipefail
DEST="public_html/mysticsparkmedia.com"
git archive --format=tar HEAD index.html assets | ssh -o BatchMode=yes hostgator-drewlawton "cd ~/$DEST && tar -xf -"
echo "Published $(git log --oneline -1)"
