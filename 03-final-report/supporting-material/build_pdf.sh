#!/usr/bin/env bash
# Rebuild report/UN03-Final-Report.pdf from the Markdown source.
# Needs pandoc and Node with Playwright (Chromium). Run from 03-final-report/.
set -euo pipefail
cd "$(dirname "$0")/.."
pandoc report/UN03-Final-Report.md -s --metadata title="UN03 Final Report" \
  -c supporting-material/report.css --embed-resources -o /tmp/un03-report.html
node -e "
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file:///tmp/un03-report.html');
await p.pdf({path:'report/UN03-Final-Report.pdf',format:'A4',printBackground:true,
margin:{top:'18mm',bottom:'18mm',left:'16mm',right:'16mm'},displayHeaderFooter:true,
headerTemplate:'<span></span>',footerTemplate:'<div style=\"font-size:8px;width:100%;text-align:center;color:#666\">UN03 Final Report · <span class=pageNumber></span> / <span class=totalPages></span></div>'});
await b.close();})();"
echo "wrote report/UN03-Final-Report.pdf"
