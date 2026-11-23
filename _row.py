import json, sys, os
p, v, f = sys.argv[1:4]
if not os.path.exists(f):
    print("%-7s %-12s FAILED" % (p, v))
    sys.exit(0)
m = json.load(open(f))["metrics"]
print("%-7s %-12s %6d %6d %6.1f%% %7.1f%% %7.2f %6.2f" % (
    p, v, m.get("generated", 0), m.get("delivered", 0),
    m.get("pdr", 0) * 100, m.get("fallbackSharePct", 0),
    m.get("txPerDelivered", 0), m.get("avgHops", 0)))
