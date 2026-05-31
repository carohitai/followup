"""Document 4 — Tally Automation Guide."""
from _docgen import *

doc = new_document()
add_footer(doc, "Kolte Associates · Document 4 · Tally Automation · Confidential — Internal Use Only")

cover(
    doc, "4",
    "Tally Automation Guide",
    "Document analysis, Tally import generation, MCP setup and report extraction with Claude",
    {"Version": "1.0", "Effective": "01-Apr-2026", "Owner": "Automation Cell", "Review": "Quarterly"},
)

h1(doc, "1.  What This Pipeline Does")
para(doc, "Once a document is filed (Documents 1–3), this pipeline turns it into Tally vouchers "
          "with minimal human keying. Claude reads the document, extracts structured data, and "
          "emits a Tally-ready import file. A Model Context Protocol (MCP) server bridges Claude "
          "and Tally so prompts can both push vouchers and pull reports.")

flow_box(doc, "START — filed document in AC sub-folder", "start")
flow_arrow(doc)
flow_box(doc, "Step 1 · Claude document analysis → structured JSON", "process")
flow_arrow(doc)
flow_box(doc, "Step 2 · Map ledgers via master_mapping (tally_company / ledgers)", "process")
flow_arrow(doc)
flow_box(doc, "Step 3 · Generate Tally XML import file", "process")
flow_arrow(doc)
flow_box(doc, "Step 4 · Push to Tally via MCP (ODBC/HTTP-XML)", "process")
flow_arrow(doc)
flow_box(doc, "Voucher accepted by Tally?", "decision")
flow_branch(doc, "NO → log error, Teams alert", "YES ▼")
flow_arrow(doc)
flow_box(doc, "Step 5 · Extract reports & reconcile", "process")
flow_arrow(doc)
flow_box(doc, "END — booked & verified", "end")

# ---------------------------------------------------------------- Step 1
h1(doc, "2.  Step 1 — Document Analysis with Claude")
para(doc, "Claude reads the compressed PDF/image and returns a strict JSON object. The prompt "
          "pins the schema so the output is deterministic and machine-parseable.")
code_block(doc, [
    "SYSTEM:",
    "You are a meticulous accounting data-extraction assistant for an Indian CA firm.",
    "Extract fields exactly as printed. Use null when a field is absent. Never invent",
    "values. Amounts are numeric (no currency symbol, no commas). Dates are YYYY-MM-DD.",
    "",
    "USER:",
    "Document type: PURCHASE INVOICE. Extract to this JSON schema and return JSON only:",
    "{",
    '  "doc_type": "purchase_invoice",',
    '  "supplier_name": str, "supplier_gstin": str|null,',
    '  "invoice_no": str, "invoice_date": "YYYY-MM-DD",',
    '  "place_of_supply": str|null,',
    '  "line_items": [ { "description": str, "hsn": str|null,',
    '      "qty": num|null, "rate": num|null, "taxable_value": num,',
    '      "gst_rate": num, "cgst": num, "sgst": num, "igst": num } ],',
    '  "taxable_total": num, "cgst_total": num, "sgst_total": num,',
    '  "igst_total": num, "round_off": num, "invoice_total": num',
    "}",
    "<attach: KA0142_PUR_INV_2026-04-18_RelianceRetail_001.pdf>",
], title="Claude prompt — purchase invoice extraction")

callout(doc, "VALIDATION",
    "Reject the extraction if taxable_total + cgst_total + sgst_total + igst_total + round_off "
    "≠ invoice_total (±1). Re-prompt Claude with the mismatch before generating the import file.",
    fill=SH_DECISION, accent=WARNING)

h3(doc, "2.1  Ledger-mapping prompt")
code_block(doc, [
    "USER:",
    "Given this extracted invoice JSON and the firm's ledger list below, decide the",
    "purchase ledger, the party ledger, and the GST ledgers. Return JSON:",
    '{ "party_ledger": str, "purchase_ledger": str,',
    '  "cgst_ledger": str, "sgst_ledger": str, "igst_ledger": str,',
    '  "confidence": 0-1, "needs_review": bool }',
    "",
    "Ledger list (from Tally for company 'Reliance Retail (FY26)'):",
    "<paste ledger master pulled via MCP — see §4.3>",
    "Rules: match supplier_gstin first, then supplier_name fuzzy >0.85.",
    "If no party ledger exists, set needs_review=true and propose a name.",
], title="Claude prompt — ledger mapping")

# ---------------------------------------------------------------- Step 2/3 import file
h1(doc, "3.  Step 2–3 — Tally Import File Generation")
para(doc, "Tally ingests XML over its HTTP gateway (default port 9000) or via an ODBC/Excel "
          "template. The pipeline renders the mapped JSON into a Tally XML envelope.")

h3(doc, "3.1  Import file flow")
flow_box(doc, "Validated invoice JSON + ledger map", "io")
flow_arrow(doc)
flow_box(doc, "Party ledger exists in Tally?", "decision")
flow_branch(doc, "NO → emit Ledger master create first", "YES ▼")
flow_arrow(doc)
flow_box(doc, "Render VOUCHER (Purchase) XML with GST ledger entries", "process")
flow_arrow(doc)
flow_box(doc, "Write KA0142_..._001.tally.xml to AC\\07_Tally\\import", "io")

code_block(doc, [
    "<ENVELOPE>",
    "  <HEADER><TALLYREQUEST>Import Data</TALLYREQUEST></HEADER>",
    "  <BODY><IMPORTDATA>",
    "    <REQUESTDESC><REPORTNAME>Vouchers</REPORTNAME>",
    "      <STATICVARIABLES>",
    "        <SVCURRENTCOMPANY>Reliance Retail (FY26)</SVCURRENTCOMPANY>",
    "      </STATICVARIABLES></REQUESTDESC>",
    "    <REQUESTDATA>",
    "      <TALLYMESSAGE>",
    '        <VOUCHER VCHTYPE="Purchase" ACTION="Create">',
    "          <DATE>20260418</DATE>",
    "          <VOUCHERTYPENAME>Purchase</VOUCHERTYPENAME>",
    "          <REFERENCE>RR/0142</REFERENCE>",
    "          <PARTYLEDGERNAME>Reliance Retail Ltd</PARTYLEDGERNAME>",
    '          <ALLLEDGERENTRIES.LIST>',
    "            <LEDGERNAME>Purchase - GST 18%</LEDGERNAME>",
    "            <ISDEEMEDPOSITIVE>No</ISDEEMEDPOSITIVE>",
    "            <AMOUNT>100000.00</AMOUNT>",
    "          </ALLLEDGERENTRIES.LIST>",
    "          <!-- CGST / SGST / party total entries follow -->",
    "        </VOUCHER>",
    "      </TALLYMESSAGE>",
    "    </REQUESTDATA>",
    "  </IMPORTDATA></BODY>",
    "</ENVELOPE>",
], title="Tally voucher XML (abridged)")

# ---------------------------------------------------------------- Step 4 MCP
h1(doc, "4.  Step 4 — MCP Server Creation")
para(doc, "An MCP server exposes Tally as tools Claude can call: push vouchers, read ledgers, "
          "pull reports. The server runs next to Tally and proxies the HTTP-XML gateway.")

h3(doc, "4.1  MCP build steps")
numbered(doc, "Enable Tally's gateway: F1 → Settings → Connectivity → 'Act as Server', port 9000.", bold_lead="Enable gateway. ")
numbered(doc, "Scaffold a server with the MCP SDK (Python or Node).", bold_lead="Scaffold. ")
numbered(doc, "Implement tools: push_voucher, list_ledgers, get_report, create_ledger.", bold_lead="Tools. ")
numbered(doc, "Map each tool to a Tally HTTP-XML request/response.", bold_lead="Bridge. ")
numbered(doc, "Register the server in claude config (mcpServers) and grant network permission.", bold_lead="Register. ")
numbered(doc, "Smoke-test list_ledgers, then push one voucher to a test company.", bold_lead="Test. ")

flow_box(doc, "Tally (port 9000, Act as Server)", "io")
flow_arrow(doc, "HTTP-XML")
flow_box(doc, "MCP server (push_voucher / list_ledgers / get_report)", "process")
flow_arrow(doc, "MCP (stdio/SSE)")
flow_box(doc, "Claude — prompts call tools to book & read", "end")

code_block(doc, [
    "# server.py — minimal Tally MCP (Python SDK)",
    "from mcp.server.fastmcp import FastMCP",
    "import requests",
    "from xml.sax.saxutils import escape",
    "",
    "mcp = FastMCP('tally-bridge')",
    "TALLY = 'http://localhost:9000'",
    "",
    "@mcp.tool()",
    "def list_ledgers(company: str) -> str:",
    "    '''Return the ledger master for a Tally company as XML.'''",
    "    xml = LEDGER_EXPORT_TEMPLATE.format(company=escape(company))",
    "    return requests.post(TALLY, data=xml, timeout=30).text",
    "",
    "@mcp.tool()",
    "def push_voucher(xml: str) -> str:",
    "    '''Import a prepared voucher XML envelope into Tally.'''",
    "    return requests.post(TALLY, data=xml, timeout=60).text",
    "",
    "@mcp.tool()",
    "def get_report(company: str, report: str, frm: str, to: str) -> str:",
    "    '''Pull a Tally report (e.g. 'Trial Balance') for a date range.'''",
    "    xml = REPORT_TEMPLATE.format(company=escape(company),",
    "                                 report=escape(report), frm=frm, to=to)",
    "    return requests.post(TALLY, data=xml, timeout=60).text",
    "",
    "if __name__ == '__main__':",
    "    mcp.run()",
], title="Tally MCP server skeleton")

code_block(doc, [
    "// claude config — register the MCP server",
    "{",
    '  "mcpServers": {',
    '    "tally-bridge": {',
    '      "command": "python",',
    '      "args": ["C:\\\\kolte\\\\mcp\\\\server.py"],',
    '      "env": { "TALLY_PORT": "9000" }',
    "    }",
    "  }",
    "}",
], title="MCP registration")

# ---------------------------------------------------------------- Step 5 reports
h1(doc, "5.  Step 5 — Report Extraction")
para(doc, "After booking, Claude pulls reports through the MCP get_report tool and reconciles "
          "against the source documents and bank data.")
table(doc,
    ["Report", "Tally report name", "Use"],
    [
        ["Trial Balance", "Trial Balance", "Post-batch sanity check"],
        ["Day Book", "Day Book", "Confirm vouchers booked"],
        ["GSTR-1 / 3B", "GST Returns", "Cross-check with filed returns"],
        ["Ledger statement", "Ledger Vouchers", "Party-wise reconciliation"],
        ["Outstanding", "Bills Receivable/Payable", "Feeds reminders (Doc 3)"],
    ],
    widths=[1.7, 2.2, 2.4])

code_block(doc, [
    "USER:",
    "Using the tally-bridge tools, for company 'Reliance Retail (FY26)':",
    "1. Call get_report('Trial Balance','2026-04-01','2026-04-30').",
    "2. Sum all PUR vouchers I filed this batch (list attached).",
    "3. Confirm the purchase-ledger movement equals my batch total.",
    "4. List any voucher in the batch NOT found in the Day Book.",
    "Return a short reconciliation table and a pass/fail verdict.",
], title="Claude prompt — post-booking reconciliation")

# ---------------------------------------------------------------- master mapping
h1(doc, "6.  Master Mapping Dependencies")
para(doc, "This pipeline reads master_mapping.xlsx (schema in Document 1 §10), specifically:")
table(doc,
    ["Column", "Used for"],
    [
        ["tally_company", "Target Tally company in every XML envelope & report call"],
        ["client_code / short_name", "Locating filed docs and naming import files"],
        ["gstin / pan", "Party-ledger matching in the mapping prompt (§2.1)"],
        ["teams_channel_id", "Posting booking failures / reconciliation results (Doc 3 §5)"],
    ],
    widths=[1.9, 4.5])

h3(doc, "6.1  Optional ledger-map sheet")
para(doc, "For high-volume clients, add a per-client ledger_map sheet so the mapping prompt is "
          "seeded deterministically instead of fuzzy-matching every run.")
table(doc,
    ["Column", "Example"],
    [
        ["client_code", "KA0142"],
        ["counterparty_gstin", "27AAACR5055K1ZB"],
        ["party_ledger", "Reliance Retail Ltd"],
        ["default_purchase_ledger", "Purchase - GST 18%"],
        ["default_sales_ledger", "Sales - GST 18%"],
    ],
    widths=[2.2, 3.0])

callout(doc, "SAFETY",
    "All MCP write tools (push_voucher, create_ledger) run against a TEST company first in dry-run. "
    "Production booking requires the batch to pass §2 validation and §5 reconciliation.",
    fill=SH_START, accent=SUCCESS)

doc.save("/home/user/followup/docs/Doc4_Tally_Automation_Guide.docx")
print("Doc4 saved")
