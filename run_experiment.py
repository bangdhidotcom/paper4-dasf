"""
Runner eksperimen DASF (ns-3.42 + Aqua-Sim-NG).

Prinsip:
  * Satu run = satu file JSON. JSON adalah satu-satunya sumber kebenaran.
  * Runner tidak menghitung ulang metrik apa pun; ia hanya merapikan JSON
    menjadi satu baris CSV. Semua metrik (PDR, delay, overhead, energi)
    dihitung di dalam simulator dari UwsnAppTag.
  * Resume otomatis: run yang file JSON-nya sudah ada dan valid akan dilewati.
  * Paralel: beberapa proses simulator sekaligus (default 4).

Jalankan dari WSL (disarankan):
    python3 /mnt/e/paper-4/research/run_experiment.py --jobs 4
atau dari Windows (runner otomatis memanggil `wsl`):
    python run_experiment.py --jobs 4
"""

import argparse
import concurrent.futures as futures
import csv
import json
import os
import platform
import subprocess
import sys
import threading
import time

# ============================================================
# KONFIGURASI
# ============================================================
PROTOCOLS = ["DBR", "EEDBR", "VBF", "DASF"]
DENSITIES = ["SPARSE", "MEDIUM", "DENSE"]
VOID_TYPES = ["NO_VOID", "SMALL_VOID", "LARGE_VOID"]
SEEDS = list(range(1, 31))

RESEARCH_DIR = os.environ.get('RESEARCH_DIR', os.path.dirname(os.path.abspath(__file__)))
WSL_DISTRO = os.environ.get('WSL_DISTRO', "Ubuntu")
WSL_USER = os.environ.get('WSL_USER', "xsar")
NS3_DIR = os.environ.get('NS3_DIR', f"/home/{WSL_USER}/ns-3.42")
BINARY_REL = "./build/src/aqua-sim-ng/ns3.42-uwsn-microbench-debug"

OUTPUT_DIR_WSL = os.environ.get('MATRIX_DIR_WSL', f"/home/{WSL_USER}/matrix4")
LOG_DIR_WSL = f"/home/{WSL_USER}/matrix4_logs"
OUTPUT_DIR_WIN = os.path.join(RESEARCH_DIR, "ws_results", "experiment", "matrix4")
LOG_DIR_WIN = os.path.join(RESEARCH_DIR, "ws_results", "logs")

TIMEOUT = {"SPARSE": 300, "MEDIUM": 420, "DENSE": 600}

IS_WINDOWS = platform.system() == "Windows"
OUTPUT_DIR = OUTPUT_DIR_WIN if IS_WINDOWS else OUTPUT_DIR_WSL
LOG_DIR = LOG_DIR_WIN if IS_WINDOWS else LOG_DIR_WSL
SUMMARY_CSV = os.path.join(RESEARCH_DIR, "summary_all_runs.csv")
LOG_FILE = os.path.join(LOG_DIR, "experiment.log")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

CSV_FIELDS = [
    "protocol", "density", "void_type", "seed",
    "total_nodes", "num_sources", "num_relays", "void_radius_m",
    "generated", "delivered", "pdr_pct",
    "avg_delay_ms", "p50_delay_ms", "max_delay_ms", "avg_hops",
    "router_tx", "data_tx", "ctrl_tx",
    "tx_per_delivered", "ctrl_per_delivered", "tx_per_generated",
    "total_energy_j", "energy_per_delivered_j",
    "fallback_share_pct", "throughput_kbps",
]

_csv_lock = threading.Lock()


def log(msg):
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with _csv_lock:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def run_name(proto, dens, void, seed):
    return f"{proto}_{dens}_{void}_seed{seed}"


def output_path_wsl(proto, dens, void, seed):
    return f"{OUTPUT_DIR_WSL}/{run_name(proto, dens, void, seed)}.json"


def output_path_local(proto, dens, void, seed):
    return os.path.join(OUTPUT_DIR, run_name(proto, dens, void, seed) + ".json")


def build_command(proto, dens, void, seed):
    out_wsl = output_path_wsl(proto, dens, void, seed)
    args = [
        f"--protocol={proto}",
        f"--density={dens}",
        f"--voidType={void}",
        f"--seed={seed}",
        f"--outputFile={out_wsl}",
        "--simTime=100",
    ]
    inner = f"cd {NS3_DIR} && ( [ -x {BINARY_REL} ] && {BINARY_REL} {' '.join(args)} || {BINARY_REL_ALT} {' '.join(args)} )"
    if IS_WINDOWS:
        return ["wsl", "-d", WSL_DISTRO, "-u", WSL_USER, "bash", "-lc", inner]
    return ["bash", "-lc", inner]


def read_result(proto, dens, void, seed):
    """Baca JSON hasil run; None kalau tidak ada / rusak."""
    path = output_path_local(proto, dens, void, seed)
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return None
    if "metrics" not in data:
        return None
    exp = data.get("experiment", {})
    topo = data.get("topology", {})
    met = data.get("metrics", {})
    return {
        "protocol": exp.get("protocol", proto),
        "density": exp.get("density", dens),
        "void_type": exp.get("voidType", void),
        "seed": exp.get("seed", seed),
        "total_nodes": topo.get("totalNodes", 0),
        "num_sources": topo.get("numSources", 0),
        "num_relays": topo.get("numRelays", 0),
        "void_radius_m": exp.get("voidRadiusM", 0.0),
        "generated": met.get("generated", 0),
        "delivered": met.get("delivered", 0),
        "pdr_pct": round(100.0 * met.get("pdr", 0.0), 4),
        "avg_delay_ms": round(met.get("avgDelayMs", 0.0), 3),
        "p50_delay_ms": round(met.get("p50DelayMs", 0.0), 3),
        "max_delay_ms": round(met.get("maxDelayMs", 0.0), 3),
        "avg_hops": round(met.get("avgHops", 0.0), 4),
        "router_tx": met.get("routerTx", 0),
        "data_tx": met.get("dataTx", 0),
        "ctrl_tx": met.get("ctrlTx", 0),
        "tx_per_delivered": round(met.get("txPerDelivered", 0.0), 4),
        "ctrl_per_delivered": round(met.get("ctrlPerDelivered", 0.0), 4),
        "tx_per_generated": round(met.get("txPerGenerated", 0.0), 4),
        "total_energy_j": round(met.get("totalEnergyJ", 0.0), 6),
        "energy_per_delivered_j": round(met.get("energyPerDeliveredJ", 0.0), 6),
        "fallback_share_pct": round(met.get("fallbackSharePct", 0.0), 4),
        "throughput_kbps": round(met.get("throughputKbps", 0.0), 4),
    }


def run_one(proto, dens, void, seed, retries=1):
    """Jalankan satu kombinasi. Return (status, row_or_None, detail)."""
    existing = read_result(proto, dens, void, seed)
    if existing is not None:
        return ("skip", existing, "")

    for attempt in range(retries + 1):
        cmd = build_command(proto, dens, void, seed)
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT[dens])
        except subprocess.TimeoutExpired:
            detail = "TIMEOUT"
            continue
        except Exception as exc:  # noqa: BLE001
            detail = f"EXC {exc}"
            continue

        row = read_result(proto, dens, void, seed)
        if row is not None:
            return ("ok", row, "")
        tail = (r.stderr or "")[-400:].replace("\n", " | ") or (r.stdout or "")[-400:]
        detail = f"rc={r.returncode} {tail}"
        if attempt < retries:
            time.sleep(2)
    return ("err", None, detail)


def write_summary(rows):
    with open(SUMMARY_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in CSV_FIELDS})


def rebuild_summary():
    """Bangun ulang CSV dari semua JSON yang ada (idempoten)."""
    rows = []
    for proto in PROTOCOLS:
        for dens in DENSITIES:
            for void in VOID_TYPES:
                for seed in SEEDS:
                    row = read_result(proto, dens, void, seed)
                    if row is not None:
                        rows.append(row)
    write_summary(rows)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--protocols", default=",".join(PROTOCOLS))
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--seeds", default=f"1-{SEEDS[-1]}")
    ap.add_argument("--summary-only", action="store_true",
                    help="hanya bangun ulang summary CSV dari JSON yang ada")
    args = ap.parse_args()

    protocols = [p.strip() for p in args.protocols.split(",") if p.strip()]
    if "-" in args.seeds:
        a, b = args.seeds.split("-")
        seeds = list(range(int(a), int(b) + 1))
    else:
        seeds = [int(s) for s in args.seeds.split(",") if s.strip()]

    if args.summary_only:
        rows = rebuild_summary()
        log(f"summary dibangun ulang: {len(rows)} run -> {SUMMARY_CSV}")
        return

    combos = [(p, d, v, s) for p in protocols for d in DENSITIES
              for v in VOID_TYPES for s in seeds]
    pending = [c for c in combos if read_result(*c) is None]

    log("=" * 60)
    log(f"platform       : {platform.system()}")
    log(f"protokol       : {len(protocols)} ({', '.join(protocols)})")
    log(f"densitas/void  : {len(DENSITIES)}x{len(VOID_TYPES)}")
    log(f"seed           : {len(seeds)}")
    log(f"total combos   : {len(combos)}")
    log(f"sudah selesai  : {len(combos) - len(pending)}")
    log(f"akan dijalankan: {len(pending)} (jobs={args.jobs})")
    log("=" * 60)

    t0 = time.time()
    done = 0
    errors = []
    with futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = {pool.submit(run_one, *c): c for c in pending}
        for fut in futures.as_completed(futs):
            proto, dens, void, seed = futs[fut]
            status, row, detail = fut.result()
            done += 1
            if row is not None:
                with _csv_lock:
                    with open(SUMMARY_CSV, "a", newline="", encoding="utf-8") as f:
                        if f.tell() == 0 or os.path.getsize(SUMMARY_CSV) == 0:
                            w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
                            w.writeheader()
                        else:
                            w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
                        w.writerow({k: row.get(k, "") for k in CSV_FIELDS})
                eta = (time.time() - t0) / done * (len(pending) - done) / 60.0
                log(f"[{done}/{len(pending)}] {proto} {dens} {void} s={seed} "
                    f"PDR={row['pdr_pct']:.1f}% delay={row['avg_delay_ms']:.1f}ms "
                    f"hops={row['avg_hops']:.2f} tx/pkt={row['tx_per_delivered']:.2f} ETA={eta:.1f}m")
            else:
                errors.append((proto, dens, void, seed, detail))
                log(f"[{done}/{len(pending)}] GAGAL {proto} {dens} {void} s={seed}: {detail}")

    log("=" * 60)
    log(f"selesai dalam {(time.time() - t0) / 60.0:.1f} menit, gagal={len(errors)}")
    if errors:
        with open(os.path.join(LOG_DIR, "failures.txt"), "w", encoding="utf-8") as f:
            for e in errors:
                f.write(repr(e) + "\n")
        log(f"detail kegagalan -> {os.path.join(LOG_DIR, 'failures.txt')}")

    # Pastikan summary konsisten dengan JSON (urutan tetap, tanpa duplikat).
    rows = rebuild_summary()
    log(f"summary: {len(rows)} baris -> {SUMMARY_CSV}")


if __name__ == "__main__":
    sys.exit(main())
