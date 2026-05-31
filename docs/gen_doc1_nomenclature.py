"""Document 1 — File Nomenclature Guide."""
from _docgen import *

doc = new_document()
add_footer(doc, "Kolte Associates · Document 1 · File Nomenclature Guide · Confidential — Internal Use Only")

cover(
    doc, "1",
    "File Nomenclature Guide",
    "Standardised naming conventions for every document category",
    {"Version": "1.0", "Effective": "01-Apr-2026", "Owner": "Document Management Cell", "Review": "Annual"},
)

# -------------------------------------------------------------------- intro
h1(doc, "1.  Purpose & Scope")
para(doc, "This guide defines the single, mandatory naming convention for every file that "
          "enters the firm's document repository. Consistent file names make documents "
          "machine-sortable, searchable by Claude-assisted automation, and unambiguous to "
          "every staff member. A file that does not follow this convention is treated as "
          "un-filed and is rejected by the batch-processing pipeline (see Document 3).")
bullet(doc, "every client document — purchase, sale, bank, loan, investment and tax.", bold_lead="Applies to: ")
bullet(doc, "scanned PDFs, photographed images, exported spreadsheets and e-mail attachments.", bold_lead="Formats: ")
bullet(doc, "all staff, articled assistants and the automated ingestion bots.", bold_lead="Audience: ")

# -------------------------------------------------------------------- master grammar
h1(doc, "2.  The Master Naming Grammar")
para(doc, "Every file name is built from ordered, lowercase tokens separated by underscores, "
          "with no spaces and no special characters other than the underscore and the hyphen "
          "used inside dates.")
code_block(doc, [
    "<ClientCode>_<Category>_<SubType>_<YYYY-MM-DD>_<Party/Ref>_<Seq>.<ext>",
    "",
    "Example:  KA0142_PUR_INV_2026-04-18_RelianceRetail_001.pdf",
], title="Canonical pattern")

table(doc,
    ["Token", "Meaning", "Rule", "Example"],
    [
        ["ClientCode", "Firm-issued client ID", "KA + 4 digits, from client master", "KA0142"],
        ["Category", "Top-level document family", "3-letter code (table §3)", "PUR"],
        ["SubType", "Document sub-classification", "3–4 letter code (per category)", "INV"],
        ["YYYY-MM-DD", "Document date (not scan date)", "ISO 8601, hyphenated", "2026-04-18"],
        ["Party/Ref", "Counter-party or reference", "CamelCase, no spaces, ≤24 chars", "RelianceRetail"],
        ["Seq", "Sequence within same day/party", "3-digit, zero-padded", "001"],
        ["ext", "File extension", "lowercase", "pdf"],
    ],
    widths=[1.1, 1.8, 2.2, 1.7])

callout(doc, "RULE",
    "Use the document's own date, never the date it was scanned or received. If the document "
    "carries no date, use the period-end date and append '_NODATE' to the Party/Ref token.")
callout(doc, "DON'T",
    "No spaces, ampersands, #, /, or client names in full. 'Final', 'Final2', 'latest' are "
    "forbidden — versioning is handled by the Seq token and the repository, not the file name.",
    fill="F5D4CF", accent=RGBColor(0x9A,0x21,0x27))

# -------------------------------------------------------------------- category codes
h1(doc, "3.  Category Codes (Top Level)")
table(doc,
    ["Code", "Category", "Typical contents"],
    [
        ["PUR", "Purchase documents", "Purchase invoices, debit notes, GRNs, purchase orders"],
        ["SAL", "Sale documents", "Sales invoices, credit notes, e-way bills, delivery challans"],
        ["BNK", "Bank statements", "Statements, pass-books, cheque images, bank advices"],
        ["LON", "Loan documents", "Sanction letters, EMI schedules, statements, agreements"],
        ["INV", "Investment details", "FD receipts, MF statements, demat, capital-gain reports"],
        ["TAX", "Tax documents", "Challans, returns, intimations, TDS certificates"],
    ],
    widths=[0.9, 2.2, 4.0])

# ============================== PURCHASE
h1(doc, "4.  Purchase Documents (PUR)")
para(doc, "Purchase documents capture inward supply. The Party/Ref token always carries the "
          "vendor's short name as recorded in the client master.")
table(doc,
    ["SubType", "Document", "Example file name"],
    [
        ["INV", "Purchase invoice / bill", "KA0142_PUR_INV_2026-04-18_RelianceRetail_001.pdf"],
        ["DRN", "Debit note", "KA0142_PUR_DRN_2026-04-22_RelianceRetail_001.pdf"],
        ["PO",  "Purchase order", "KA0142_PUR_PO_2026-04-10_RelianceRetail_001.pdf"],
        ["GRN", "Goods receipt note", "KA0142_PUR_GRN_2026-04-19_RelianceRetail_001.pdf"],
        ["EXP", "Expense / petty-cash bill", "KA0142_PUR_EXP_2026-04-30_MiscConveyance_007.jpg"],
        ["IMP", "Import / bill of entry", "KA0142_PUR_IMP_2026-04-15_BOE7781234_001.pdf"],
    ],
    widths=[0.9, 2.2, 4.0])

# ============================== SALE
h1(doc, "5.  Sale Documents (SAL)")
para(doc, "Sale documents capture outward supply. Party/Ref carries the customer short name; "
          "for B2C consolidated sales use 'B2CRetail'.")
table(doc,
    ["SubType", "Document", "Example file name"],
    [
        ["INV", "Tax invoice", "KA0142_SAL_INV_2026-04-18_TataMotors_014.pdf"],
        ["CRN", "Credit note", "KA0142_SAL_CRN_2026-04-25_TataMotors_001.pdf"],
        ["EWB", "E-way bill", "KA0142_SAL_EWB_2026-04-18_TataMotors_014.pdf"],
        ["DC",  "Delivery challan", "KA0142_SAL_DC_2026-04-17_TataMotors_014.pdf"],
        ["EXP", "Export invoice / LUT", "KA0142_SAL_EXP_2026-04-20_AcmeLLCUSA_003.pdf"],
        ["PRO", "Proforma invoice", "KA0142_SAL_PRO_2026-04-12_TataMotors_002.pdf"],
    ],
    widths=[0.9, 2.2, 4.0])

# ============================== BANK
h1(doc, "6.  Bank Statements (BNK)")
para(doc, "For bank documents the Party/Ref token is the bank short code plus the last four "
          "digits of the account, e.g. 'HDFC4421'. Statements use the statement period as the date "
          "(period-start date).")
table(doc,
    ["SubType", "Document", "Example file name"],
    [
        ["STMT", "Account statement (monthly)", "KA0142_BNK_STMT_2026-04-01_HDFC4421_001.pdf"],
        ["STMT", "Account statement (annual)", "KA0142_BNK_STMT_2025-04-01_HDFC4421_FY26.pdf"],
        ["PASS", "Pass-book scan", "KA0142_BNK_PASS_2026-04-30_SBI9087_001.pdf"],
        ["CHQ",  "Cheque image", "KA0142_BNK_CHQ_2026-04-14_HDFC4421_000456.jpg"],
        ["ADV",  "Bank advice / credit memo", "KA0142_BNK_ADV_2026-04-09_ICICI3310_001.pdf"],
        ["RECO", "Reconciliation working", "KA0142_BNK_RECO_2026-04-30_HDFC4421_001.xlsx"],
    ],
    widths=[0.9, 2.2, 4.0])
callout(doc, "BANK SHORT CODES",
    "HDFC, ICICI, SBI, AXIS, KOTAK, PNB, BOB, IDBI, YES, IDFC, FED. Maintain new codes in the "
    "master mapping file (§9) before first use.", fill=SH_BOX, accent=INFO)

# ============================== LOAN
h1(doc, "7.  Loan Documents (LON)")
table(doc,
    ["SubType", "Document", "Example file name"],
    [
        ["SANC", "Sanction / offer letter", "KA0142_LON_SANC_2025-06-01_HDFCTermLoan_001.pdf"],
        ["AGMT", "Loan agreement", "KA0142_LON_AGMT_2025-06-05_HDFCTermLoan_001.pdf"],
        ["SCHD", "Repayment / EMI schedule", "KA0142_LON_SCHD_2025-06-05_HDFCTermLoan_001.pdf"],
        ["STMT", "Loan account statement", "KA0142_LON_STMT_2026-04-01_HDFCTermLoan_001.pdf"],
        ["INTC", "Interest certificate", "KA0142_LON_INTC_2026-04-15_HDFCTermLoan_FY26.pdf"],
        ["NOC",  "No-objection / closure", "KA0142_LON_NOC_2026-03-31_HDFCTermLoan_001.pdf"],
    ],
    widths=[0.9, 2.2, 4.0])

# ============================== INVESTMENT
h1(doc, "8.  Investment Details (INV)")
para(doc, "Note: investment files use category code INV; do not confuse with the SubType 'INV' "
          "(invoice). Party/Ref carries the institution short name.")
table(doc,
    ["SubType", "Document", "Example file name"],
    [
        ["FD",   "Fixed-deposit receipt", "KA0142_INV_FD_2025-09-12_HDFCFD_001.pdf"],
        ["MF",   "Mutual-fund statement", "KA0142_INV_MF_2026-03-31_CAMS_FY26.pdf"],
        ["DMAT", "Demat holding statement", "KA0142_INV_DMAT_2026-03-31_Zerodha_001.pdf"],
        ["CG",   "Capital-gain statement", "KA0142_INV_CG_2026-03-31_Zerodha_FY26.pdf"],
        ["SHR",  "Share / equity certificate", "KA0142_INV_SHR_2025-11-20_NSDL_001.pdf"],
        ["INS",  "Insurance / ULIP", "KA0142_INV_INS_2026-02-14_LICJeevan_001.pdf"],
    ],
    widths=[0.9, 2.2, 4.0])

# ============================== TAX
h1(doc, "9.  Tax Documents (TAX)")
para(doc, "Tax documents drive the AC / GST / IT / ROC sub-folders described in Document 2. "
          "Use the assessment year or return period in Party/Ref where relevant.")
table(doc,
    ["SubType", "Document", "Example file name"],
    [
        ["GSTR", "GST return (R1/3B/9)", "KA0142_TAX_GSTR_2026-04-30_GSTR3B-Apr26_001.pdf"],
        ["GCHL", "GST challan", "KA0142_TAX_GCHL_2026-04-20_PMT06-Apr26_001.pdf"],
        ["ITR",  "Income-tax return", "KA0142_TAX_ITR_2026-07-31_ITR3-AY2627_001.pdf"],
        ["ICHL", "IT challan / advance tax", "KA0142_TAX_ICHL_2026-06-15_Q1AdvTax_001.pdf"],
        ["TDS",  "TDS certificate / return", "KA0142_TAX_TDS_2026-05-31_Form16A-Q4_001.pdf"],
        ["INTM", "Notice / intimation", "KA0142_TAX_INTM_2026-04-08_143-1-AY2526_001.pdf"],
        ["ROC",  "ROC filing (MCA)", "KA0142_TAX_ROC_2026-09-30_AOC4-FY26_001.pdf"],
    ],
    widths=[0.9, 2.2, 4.2])

# -------------------------------------------------------------------- master mapping
h1(doc, "10.  Master Mapping File")
para(doc, "All codes referenced above are governed by a single master mapping workbook stored at "
          "the repository root and version-controlled. The automation in Documents 3 and 4 reads "
          "this file to validate names and to resolve client codes, Teams channels and Tally ledgers.")
para(doc, "File: master_mapping.xlsx — one sheet per lookup. Core schema below (this exact schema "
          "is reused verbatim in Documents 2, 3 and 4).", italic=True)
table(doc,
    ["Column", "Type", "Description", "Example"],
    [
        ["client_code", "text", "Primary key, KA + 4 digits", "KA0142"],
        ["client_name", "text", "Legal name", "Reliance Retail Ltd"],
        ["short_name", "text", "CamelCase folder/party token", "RelianceRetail"],
        ["gstin", "text", "15-char GSTIN", "27AAACR5055K1ZB"],
        ["pan", "text", "10-char PAN", "AAACR5055K"],
        ["category_codes", "list", "Active categories for client", "PUR;SAL;BNK;TAX"],
        ["teams_channel_id", "text", "Linked Teams channel (Doc 3)", "19:abc...@thread.tacv2"],
        ["tally_company", "text", "Tally company name (Doc 4)", "Reliance Retail (FY26)"],
        ["folder_root", "text", "Repository path", "\\\\repo\\KA0142"],
    ],
    widths=[1.4, 0.8, 2.5, 2.0])
callout(doc, "GOVERNANCE",
    "Only the Document Management Cell may add or edit rows in master_mapping.xlsx. Every new "
    "vendor/bank/institution short name must be registered here before a file using it is filed.",
    fill=SH_START, accent=SUCCESS)

# -------------------------------------------------------------------- quick reference
h1(doc, "11.  One-Page Quick Reference")
table(doc,
    ["You have…", "Category", "SubType", "Date to use"],
    [
        ["A bill you paid", "PUR", "INV", "Invoice date"],
        ["A bill you raised", "SAL", "INV", "Invoice date"],
        ["Monthly bank statement", "BNK", "STMT", "Period start"],
        ["EMI schedule", "LON", "SCHD", "Sanction date"],
        ["FD receipt", "INV", "FD", "Deposit date"],
        ["GST 3B filed", "TAX", "GSTR", "Filing date"],
        ["IT notice received", "TAX", "INTM", "Notice date"],
        ["ROC annual filing", "TAX", "ROC", "Filing date"],
    ],
    widths=[2.2, 1.1, 1.1, 1.6])

doc.save("/home/user/followup/docs/Doc1_File_Nomenclature_Guide.docx")
print("Doc1 saved")
