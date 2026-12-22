#!/bin/sh
# Puts the committed site/ folder online: it becomes the whole content of the gh-pages branch, which GitHub Pages serves.
set -e
cd "$(dirname "$0")/.."
[ -z "$(git status --porcelain site)" ] || { echo "Commit the changes in site/ first."; exit 1; }
git fetch -q origin gh-pages
commit=$(git commit-tree HEAD:site -p FETCH_HEAD -m "Publish $(git rev-parse --short HEAD)")
git push origin "$commit:refs/heads/gh-pages"
