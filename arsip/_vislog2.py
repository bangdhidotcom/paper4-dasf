for v in ("NO_VOID","SMALL_VOID","LARGE_VOID"):
    d=open(f"/tmp/vis_{v}.log","rb").read().decode("utf-8","replace")
    print(v,
          "loopdrop=",d.count("visited-loop drop"),
          "fb_proc=",d.count("DASF FALLBACK: Processing"),
          "trigger=",d.count("DASF TRIGGER"))
