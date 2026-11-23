#!/usr/bin/env bash
set -u
S=/home/xsar/ns-3.42/src/aqua-sim-ng/model
echo "===== AquaSimHeader: Deserialize (apakah m_size di-set?) ====="
sed -n '/AquaSimHeader::Deserialize/,/^}/p' "$S/aqua-sim-header.cc"
echo
echo "===== AquaSimHeader: konstruktor m_size ====="
grep -nE 'm_size' "$S/aqua-sim-header.cc" | head -20
echo
echo "===== AquaSimHeader::GetSerializedSize ====="
grep -nE 'GetSerializedSize' -A25 "$S/aqua-sim-header.cc" | head -40
