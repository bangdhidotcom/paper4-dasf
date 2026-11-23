#!/usr/bin/env python3
"""
Smoke test untuk uwsn-microbench (DASF thesis, ns-3.42 + Aqua-Sim-NG).

Tujuan: mendeteksi BUG FATAL pada jalur paket sebelum menjalankan matriks
1.620 run. Setiap protokol dijalankan singkat (simTime pendek) pada satu
kondisi, lalu metriknya diperiksa dengan aturan sanity berikut:

  generated > 0                 -> paket aplikasi benar-benar dibuat
  delivered >= 0                -> tidak crash
  pdr <= 1.0                    -> tag/dedupe benar (tidak double-count)
  avgDelayMs < simTime*1000     -> genNs/rxNs masuk akal (bukan delay negatif)
  avgDelayMs > 0                -> timestamp benar-benar terpasang
  txPerDelivered >= 1           -> SendDown benar-benar terpanggil
  totalEnergyJ > 0              -> energy model aktif

Catatan: PDR rendah pada simTime pendek itu WAJAR (beacon warm-up),
sehingga ambang PDR hanya peringatan, bukan kegagalan.

Pemakaian:
    python smoke_test.py                  # semua protokol, 30 s
    python smoke_test.py --sim-time 60
    python smoke_test.py --protocols DBR,DASF
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import tempfile
import time

PROTOCOLS = ["DBR", "EEDBR", "VBF", "DASF"]

RESEARCH_DIR = os.environ.get('RESEARCH_DIR', os.path.dirname(os.path.abspath(__file__)))
WSL_DISTRO = os.environ.get('WSL_DISTRO', "Ubuntu")
WSL_USER = os.environ.get('WSL_USER', "xsar")
NS3_DIR = os.environ.get('NS3_DIR', f"/home/{WSL_USER}/ns-3.42")


def to_wsl_path(win_path: str) -> str:
    """E:\\paper-4\\research\\x.json -> /mnt/e/paper-4/research/x.json"""
    p = os.path.abspath(win_path).replace("\\", "/")
    drive = p[0].lower()
    return f"/mnt/{drive}{p[2:]}"


def build_cmd(proto: str, density: str, void_type: str, seed: int,
              sim_time: int, out_win: str) -> list[str]:
    args = (
        f"uwsn-microbench --protocol={proto} --density={density} "
        f"--voidType={void_type} --seed={seed} --simTime={sim_time} "
        f"--outputFile={to_wsl_path(out_win)}"
    )
    if platform.system() == "Windows":
        return ["wsl", "-d", WSL_DISTRO, "-u", WSL_USER, "bash", "-lc",
                f"cd {NS3_DIR} && ./ns3 run '{args}'"]
    return ["bash", "-lc", f"cd {NS3_DIR} && ./ns3 run '{args}'"]


def check(metrics: dict, sim_time: int) -> tuple[list[str], list[str]]:
    """Kembalikan (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []

    gen = metrics.get("generated", 0)
    dlv = metrics.get("delivered", 0)
    pdr = metrics.get("pdr", 0.0)
    delay = metrics.get("avgDelayMs", 0.0)
    txpd = metrics.get("txPerDelivered", 0.0)
    energy = metrics.get("totalEnergyJ", 0.0)

    if gen <= 0:
        errors.append("generated == 0 (paket aplikasi tidak pernah dibuat)")
    if dlv < 0 or dlv > gen:
        errors.append(f"delivered={dlv} di luar [0, generated={gen}]")
    if pdr < 0.0 or pdr > 1.0:
        errors.append(f"pdr={pdr} di luar [0,1] (tag/dedupe salah)")
    if dlv > 0:
        if delay <= 0.0:
            errors.append(f"avgDelayMs={delay} <= 0 padahal ada paket terkirim")
        if delay > sim_time * 1000.0:
            errors.append(f"avgDelayMs={delay} > simTime ({sim_time * 1000:.0f} ms)")
        if txpd < 1.0:
            errors.append(f"txPerDelivered={txpd} < 1 (SendDown tidak terhitung)")
    if energy <= 0.0:
        errors.append("totalEnergyJ == 0 (energy model tidak aktif)")
    if dlv == 0:
        warnings.append("PDR 0% pada run pendek: cek apakah beacon warm-up cukup")
    elif pdr < 0.05:
        warnings.append(f"PDR sangat rendah ({pdr * 100:.1f}%) pada run pendek")

    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--protocols", default=",".join(PROTOCOLS))
    ap.add_argument("--density", default="SPARSE")
    ap.add_argument("--void-type", default="NO_VOID")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--sim-time", type=int, default=30)
    args = ap.parse_args()

    protocols = [p.strip() for p in args.protocols.split(",") if p.strip()]
    tmpdir = tempfile.mkdtemp(prefix="uwsn_smoke_")

    print(f"smoke test: {len(protocols)} protokol, simTime={args.sim_time}s, "
          f"{args.density}/{args.void_type}/seed={args.seed}")
    print("=" * 78)

    failures = 0
    rows: list[tuple[str, str, dict | None]] = []

    for proto in protocols:
        out_win = os.path.join(tmpdir, f"smoke_{proto}.json")
        if os.path.exists(out_win):
            os.remove(out_win)
        t0 = time.time()
        proc = subprocess.run(build_cmd(proto, args.density, args.void_type,
                                        args.seed, args.sim_time, out_win),
                              capture_output=True, text=True)
        elapsed = time.time() - t0

        if proc.returncode != 0:
            print(f"{proto:7s} GAGAL jalan (exit={proc.returncode}, {elapsed:.1f}s)")
            tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-6:]
            for line in tail:
                print(f"        {line}")
            failures += 1
            rows.append((proto, "RUN_FAIL", None))
            continue

        if not os.path.exists(out_win):
            print(f"{proto:7s} GAGAL: JSON output tidak terbentuk")
            failures += 1
            rows.append((proto, "NO_JSON", None))
            continue

        with open(out_win, "r", encoding="utf-8") as f:
            data = json.load(f)
        met = data.get("metrics", {})
        errors, warnings = check(met, args.sim_time)

        status = "OK" if not errors else "FAIL"
        if errors:
            failures += 1
        print(f"{proto:7s} {status:4s} {elapsed:5.1f}s  "
              f"gen={met.get('generated', 0):5d} dlv={met.get('delivered', 0):5d} "
              f"PDR={100.0 * met.get('pdr', 0.0):6.2f}%  "
              f"delay={met.get('avgDelayMs', 0.0):8.2f}ms  "
              f"hops={met.get('avgHops', 0.0):5.2f}  "
              f"tx/pkt={met.get('txPerDelivered', 0.0):6.2f}  "
              f"(data={met.get('dataTx', 0)}, ctrl={met.get('ctrlTx', 0)})  "
              f"E={met.get('totalEnergyJ', 0.0):8.3f}J")
        for e in errors:
            print(f"        ERROR: {e}")
        for w in warnings:
            print(f"        WARN : {w}")
        rows.append((proto, status, met))

    print("=" * 78)
    print(f"hasil: {len(protocols) - failures}/{len(protocols)} protokol lolos")
    print(f"artefak JSON: {tmpdir}")

    if failures:
        print("\nPROTOKOL BERMASALAH:")
        for proto, status, _ in rows:
            if status != "OK":
                print(f"  - {proto} ({status})")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
