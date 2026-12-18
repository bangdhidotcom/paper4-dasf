#!/usr/bin/env bash
# Refactor token lama di root /home/xsar/ns-3.42 (skrip tes lama).
set -u
cd /home/xsar/ns-3.42 || exit 1

files=$(grep -l 'DASF\|Dasf\|dasf\|DBR-DAF\|DBRDAF\|dbrDaf\|dbrdaf' ./*.sh 2>/dev/null)
for f in $files; do
  sed -i -e 's/DBR-DAF/GDSF/g' -e 's/DBRDAF/GDSF/g' -e 's/dbrDaf/dgsf/g' \
         -e 's/dbrdaf/dgsf/g' -e 's/DASF/GDSF/g' -e 's/Dasf/Gdsf/g' \
         -e 's/dasf/dgsf/g' "$f"
  echo "  sed: $f"
done

[ -f dasf_test.sh ] && mv dasf_test.sh dgsf_test.sh && echo "  rename: dasf_test.sh -> dgsf_test.sh"
[ -f test_dbrdaf.sh ] && mv test_dbrdaf.sh test_dgsf.sh && echo "  rename: test_dbrdaf.sh -> test_dgsf.sh"

echo '--- sweep root ---'
n=0
for pat in DASF Dasf dasf DBR-DAF DBRDAF dbrDaf dbrdaf; do
  c=$(grep -l "$pat" ./*.sh 2>/dev/null | wc -l)
  echo "  [$pat] file: $c"
  n=$((n+c))
done
echo "ROOT: $([ "$n" -eq 0 ] && echo BERSIH || echo MASIH ADA)"
