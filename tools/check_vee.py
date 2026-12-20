"""Sanity-check a VEE .vee text file before opening it in VEE.

Checks: balanced parentheses, and that every (connect Dsrc:p Ddst:q) refers to
devices and pins that exist (pin 0 = sequence pin, always present).
Usage: python tools/check_vee.py file.vee [...]
"""
import re, sys

def tokenize(s):
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in '()':
            yield c; i += 1
        elif c == '"':
            j = i + 1
            while j < n and s[j] != '"':
                j += 2 if s[j] == '\\' else 1
            yield s[i:j + 1]; i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not s[j].isspace() and s[j] not in '()"':
                j += 1
            yield s[i:j]; i = j

def parse(s):
    stack = [[]]
    for t in tokenize(s):
        if t == '(':
            stack.append([])
        elif t == ')':
            if len(stack) == 1:
                raise ValueError("unbalanced: extra ')'")
            x = stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t)
    if len(stack) != 1:
        raise ValueError(f"unbalanced: {len(stack)-1} unclosed '('")
    return stack[0]

def child(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]

def check_context(ctx, path, errs):
    for dl in child(ctx, 'deviceList'):
        devs = {}
        # In (connect Dn:p ...) n is the device's POSITION in deviceList, not its id
        for pos, d in enumerate(child(dl, 'device')):
            did, kind = int(d[1]), d[2]
            ins = outs = 0
            for itf in child(d, 'interface'):
                ins = len(child(itf, 'input')); outs = len(child(itf, 'output'))
            devs[pos] = (kind, ins, outs)
            check_context(d, f"{path}/D{did}:{kind}", errs)
        for cfg in child(dl, 'configuration'):
            for c in child(cfg, 'connect'):
                ends = []
                for x, io in ((c[1], 'output'), (c[2], 'input')):
                    if x.startswith('D'):   # I1:1 / O1:1 are UserObject terminals
                        dev, pin = map(int, x[1:].split(':')); ends.append((dev, pin, io))
                for dev, pin, io in ends:
                    if dev not in devs:
                        errs.append(f"{path}: connect {c[1]} {c[2]}: no device D{dev}")
                        continue
                    kind, ins, outs = devs[dev]
                    have = outs if io == 'output' else ins
                    if pin > have:
                        errs.append(f"{path}: connect {c[1]} {c[2]}: D{dev} ({kind}) has no {io} {pin} (has {have})")

def main(files):
    ok = True
    for f in files:
        errs = []
        try:
            tree = parse(open(f, encoding='latin-1').read())
            for root in child(tree, 'device'):
                check_context(root, 'Main', errs)
        except ValueError as e:
            errs.append(str(e))
        print(f"{f}: {'OK' if not errs else 'PROBLEMS'}")
        for e in errs:
            print("  -", e)
        ok &= not errs
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main(sys.argv[1:])
