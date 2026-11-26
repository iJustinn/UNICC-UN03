#!/bin/zsh
# Build blind pack into Drive, add Trial Key tab to Runs log, zip the pack.
D="/Users/ijustin/Library/CloudStorage/GoogleDrive-owner-email-redacted/My Drive/ing/UNICC/objective-04"
cd ${0:A:h}
rm -rf blindout && ../venv/bin/python -I build_blind.py blindout || exit 1
../venv/bin/python -I - <<'PY'
import openpyxl
k = openpyxl.load_workbook("blindout/O4-Trial-Key.xlsx").active
wb = openpyxl.load_workbook("Justin-Zhong-O4-Runs-Log-v1.0.xlsx")
if "Trial Key" in wb.sheetnames: del wb["Trial Key"]
ws = wb.create_sheet("Trial Key")
for r in k.iter_rows(values_only=True): ws.append(list(r))
wb.save("Justin-Zhong-O4-Runs-Log-v1.0.xlsx"); print("trial key rows", ws.max_row - 1)
PY
rm -rf "$D/O4-Scoring-Pack-blind" "$D/O4-Scoring-Pack-blind.zip"
cp -R blindout/O4-Scoring-Pack-blind "$D/" && cp blindout/O4-Trial-Key.xlsx Justin-Zhong-O4-Runs-Log-v1.0.xlsx "$D/"
(cd blindout && zip -qr "$D/O4-Scoring-Pack-blind.zip" O4-Scoring-Pack-blind)
cp build_blind.py finalize_pack.sh add_vc.py "$D/src/"
echo "pack: $(ls "$D/O4-Scoring-Pack-blind/evidence/blind" | wc -l) transcripts; zip $(du -h "$D/O4-Scoring-Pack-blind.zip" | cut -f1)"
