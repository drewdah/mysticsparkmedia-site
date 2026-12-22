"""Cache-busting for a deploy: add a fingerprint to every link to a file under /assets/.

    python stamp.py <folder holding a copy of the site>

Each link such as /assets/site.css becomes /assets/site.css?v=1a2b3c4d, where the tag is taken from
the file's contents. A file that changes gets a new address, so browsers fetch it at once; a file
that has not changed keeps its address and stays cached. Any ?v= already on a link is replaced.

Stylesheets are stamped first (their own links to fonts and pictures), and the pages after, so a
page's link to a stylesheet changes whenever anything that stylesheet points at changes.
deploy.sh runs this on a temporary copy; the files in the repo are never touched.
"""
import hashlib
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1])
LINK = re.compile(r'''(?<=["'(=,\s])(/assets/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+)(\?v=[A-Za-z0-9]+)?''')
tags = {}


def tag(url):
    if url not in tags:
        f = root / url.lstrip('/')
        tags[url] = hashlib.sha1(f.read_bytes()).hexdigest()[:8] if f.is_file() else None
    return tags[url]


def stamp(path):
    text = path.read_text(encoding='utf-8', newline='')
    out = LINK.sub(lambda m: m.group(1) + ('?v=' + tag(m.group(1)) if tag(m.group(1)) else ''), text)
    if out != text:
        path.write_text(out, encoding='utf-8', newline='')
    return len(LINK.findall(text))


count = 0
for kind in ('*.css', '*.js', '*.webmanifest', '*.html'):      # stylesheets before the pages that link them
    for p in sorted(root.rglob(kind)):
        count += stamp(p)
missing = sorted(u for u, t in tags.items() if t is None)
print('Stamped %d links to %d files.' % (count, sum(1 for t in tags.values() if t)))
if missing:
    print('These links point at files that are not in the site:', ', '.join(missing), file=sys.stderr)
    sys.exit(1)
