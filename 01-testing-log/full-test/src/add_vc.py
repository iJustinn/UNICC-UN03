"""Rebuild the Runs log's Verified Contacts tab: bank v0.2.5 rows + O4 rows from verified-o4.csv (idempotent)."""
import csv, openpyxl
bank = list(openpyxl.load_workbook("../bank-v0.2.5.xlsx", read_only=True)["Verified Contacts"].iter_rows(values_only=True))
wb = openpyxl.load_workbook("Justin-Zhong-O4-Runs-Log-v1.0.xlsx"); ws = wb["Verified Contacts"]
ws.delete_rows(1, ws.max_row)
for r in bank: ws.append(list(r))
for d in csv.DictReader(open("verified-o4.csv")):
    ws.append([d["country"], d["item_as_cited_by_ai"], d["result"], d["correct_value_or_note"], d["source"], d["checked_on"], "O4 full run (Nov 7-9, 2026)"])
wb.save("Justin-Zhong-O4-Runs-Log-v1.0.xlsx"); print("rows", ws.max_row - 1)
