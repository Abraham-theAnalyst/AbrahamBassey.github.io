import re
from pathlib import Path

FILE = Path('index.html')
text = FILE.read_text(encoding='utf-8')

# remove comments
text_nocomments = re.sub(r'<!--.*?-->', '', text, flags=re.S)

# find tags
tag_re = re.compile(r'<(/?)([a-zA-Z0-9:-]+)([^>]*)>', re.S)
void_tags = set(['area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'])

stack = []
errors = []

in_ignored = False
ignored_tag = None

for m in tag_re.finditer(text_nocomments):
    closing, name, rest = m.group(1), m.group(2).lower(), m.group(3)
    full = m.group(0)
    # handle script/style content by ignoring until their close
    if name in ('script','style') and closing == '':
        stack.append(name)
        in_ignored = True
        ignored_tag = name
        continue
    if in_ignored:
        if closing == '/' and name == ignored_tag:
            # pop the ignored tag
            if stack and stack[-1] == name:
                stack.pop()
            in_ignored = False
            ignored_tag = None
        continue
    # self-closing or void
    if rest.strip().endswith('/') or name in void_tags:
        continue
    if closing == '/':
        if stack and stack[-1] == name:
            stack.pop()
        else:
            errors.append(f"Unmatched closing tag </{name}> at pos {m.start()}")
    else:
        stack.append(name)

if stack:
    errors.append('Unclosed tags remain on stack: ' + ' > '.join(stack))

# find attributes without quotes (simple heuristic)
attr_errors = []
for attr_match in re.finditer(r"(href|src|action)=([^\"'>\s]+)", text):
    attr, val = attr_match.group(1), attr_match.group(2)
    attr_errors.append(f"Attribute {attr} without quotes: {val} at pos {attr_match.start()}")

if not errors and not attr_errors:
    print('OK: no obvious unbalanced tags or unquoted href/src/action attributes found')
else:
    print('ISSUES FOUND:')
    for e in errors:
        print(' -', e)
    for a in attr_errors:
        print(' -', a)
