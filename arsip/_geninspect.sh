#!/usr/bin/env bash
grep -n -E 'dataGenerated|generated|UwsnAppTag|AppTx|TraceConnect' /home/xsar/ns-3.42/src/aqua-sim-ng/examples/uwsn-microbench.cc | head -60
