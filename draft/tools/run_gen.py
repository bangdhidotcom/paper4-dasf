import subprocess, os
res = subprocess.run(["python", r"E:\paper-4\research\draft\tools\generate_bab3_pure.py"], capture_output=True, text=True)
print("STDOUT:", res.stdout)
print("STDERR:", res.stderr)
for f in os.listdir(r"E:\paper-4\research\draft\gambar"):
    p = os.path.join(r"E:\paper-4\research\draft\gambar", f)
    print(f"{f}: {os.path.getsize(p)} bytes")
