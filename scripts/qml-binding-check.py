#!/usr/bin/env python3
"""Fail when one QML object binds the same property twice.

Quickshell refuses to build a panel that sets one property twice in one object
and says only "Property value set multiple times" — the popup then stays shut
while the host route still answers. This check finds that defect before the
shell does, without Quickshell on the machine.

    python3 scripts/qml-binding-check.py Panel.qml IconButton.qml BarWidget.qml

Known limit: braces inside string literals are counted, and a JS block is
recognised by the token before its brace (function, if, else, for, while,
switch, try, catch) or by a trailing ')'. A JS object literal inside such a
block is therefore ignored — it is a value, not a QML object.
"""
import re
import sys

KEY = re.compile(r'^(\s*)([A-Za-z_][A-Za-z0-9_.]*)\s*:')
JS_TOKENS = ('function', 'if', 'else', 'for', 'while', 'switch', 'try', 'catch', 'return')


def check(path):
    problems = []
    stack = []  # [kind, name, keys: {key: lineno}]
    with open(path, encoding='utf-8') as handle:
        lines = handle.readlines()

    for lineno, line in enumerate(lines, 1):
        code = line.split('//')[0]

        # A block's own line decides what the block is.
        if '{' in code:
            head = code.split('{')[0].strip()
            last = re.split(r'[\s(]', head)[-1] if head else ''
            is_js = last in JS_TOKENS or head.endswith(')')
            stack.append(['js' if is_js else 'object', re.sub(r'\s+', ' ', head)[:60] or '(anonymous)', {}])

        match = KEY.match(code)
        if match and stack and not any(scope[0] == 'js' for scope in stack):
            key = match.group(2)
            keys = stack[-1][2]
            if key in keys:
                problems.append('%s:%d: "%s" bound twice in %s (first at line %d)'
                                % (path, lineno, key, stack[-1][1], keys[key]))
            else:
                keys[key] = lineno

        # Closers pop the block they close.
        for _ in range(code.count('}')):
            if stack:
                stack.pop()

    return problems


def main(paths):
    problems = []
    for path in paths:
        problems.extend(check(path))
    for problem in problems:
        print(problem)
    print('%d file(s), %d duplicate binding(s)' % (len(paths), len(problems)))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:] or ['Panel.qml', 'IconButton.qml', 'BarWidget.qml']))
