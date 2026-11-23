import json, os, sys

for f in sys.argv[1:]:
    if not os.path.exists(f):
        print("== %s : MISSING" % os.path.basename(f))
        continue
    m = json.load(open(f))["metrics"]
    print("== " + os.path.basename(f))
    for k, v in m.items():
        print("   %-24s %s" % (k, v))
