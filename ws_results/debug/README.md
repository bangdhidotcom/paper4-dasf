# Folder hasil uji optimasi DASF (P1 + P2)

Dibuat 2026-11-23. Path yang diminta: `ws_result/debug`; yang dipakai: `ws_results/debug` (plural), mengikuti konvensi seluruh skrip dan data final proyek.

## Isi folder

```text
debug/
  seed3/            -> 108 JSON, P1 + P2 penuh (beacon dimatikan). REGRESI -19,29 pp.
  seed3_beaconfix/  -> 108 JSON, P1 + header 52 B + beacon restored, threshold 5. REGRESI -10,76 pp.
  seed3_thresh20/   -> 108 JSON, P1 + header 52 B + beacon restored, threshold 20. REGRESI -5,79 pp.
  seed10/           -> hanya dibuat setelah instruksi lanjut
  seed30/           -> hanya jika diperintahkan eksplisit
```

Setiap folder berisi: `summary_seed3.csv`, `bandingkan_seed3.txt`, `LAPORAN_STOP_GATE.md`.

Struktur file aktual: `{DENSITY}/{VOID}/{PROTO}_{seed}.json` (mis. `SPARSE/NO_VOID/DBR_1.json`), bukan nama flat.

Kolom ringkasan: `density,void,protocol,seed,generated,delivered,pdr,avgDelayMs,avgHops,txPerDelivered,energyPerDeliveredJ,ctrlTx,totalEnergyJ,fallbackSharePct`.

Data final `ws_results/experiment/matrix4/` **tidak boleh ditimpa**. Setiap kampanye 3 seed dihentikan dan dilaporkan sebelum 10 seed dijalankan.
