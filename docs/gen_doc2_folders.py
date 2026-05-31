"""Document 2 — Folder Hierarchy Structure."""
from _docgen import *

doc = new_document()
add_footer(doc, "Kolte Associates · Document 2 · Folder Hierarchy Structure · Confidential — Internal Use Only")

cover(
    doc, "2",
    "Folder Hierarchy Structure",
    "Year-wise repository layout, AC / GST / IT / ROC sub-folders and the client master",
    {"Version": "1.0", "Effective": "01-Apr-2026", "Owner": "Document Management Cell", "Review": "Annual"},
)

h1(doc, "1.  Design Principles")
bullet(doc, "every client owns one root folder, keyed by client code (Document 1, §10).", bold_lead="Client-first: ")
bullet(doc, "under each client, financial years are the next level so archival and retention are trivial.", bold_lead="Year-wise: ")
bullet(doc, "the four compliance streams AC, GST, IT and ROC are fixed sub-folders in every FY.", bold_lead="Four streams: ")
bullet(doc, "folder paths are derivable from the file name alone — the bots never guess.", bold_lead="Deterministic: ")

h1(doc, "2.  Top-Level Repository Layout")
code_block(doc, [
    "\\\\repo\\                                  (repository root)",
    "├── _MASTER\\                              (client master + mapping)",
    "│   ├── master_mapping.xlsx",
    "│   ├── client_master.xlsx",
    "│   └── code_registry.xlsx",
    "├── _TEMPLATES\\                           (blank working papers, checklists)",
    "├── _INBOX\\                               (un-filed drop zone for the bots)",
    "│   ├── 00_raw\\",
    "│   ├── 10_compressed\\",
    "│   └── 90_rejected\\",
    "├── KA0001\\                               (one folder per client)",
    "├── KA0142\\",
    "│   └── ...",
    "└── KA9999\\",
], title="Repository root")

h1(doc, "3.  Year-Wise Client Folder")
para(doc, "Inside each client root, folders are created per financial year (Indian FY: 1-Apr to "
          "31-Mar) labelled FY<startYY>-<endYY>. Each FY contains the four fixed compliance "
          "sub-folders plus a shared documents area.")
code_block(doc, [
    "KA0142\\                                   Reliance Retail Ltd",
    "├── _CLIENT_INFO\\                         KYC, constitution, contacts",
    "│   ├── KA0142_KYC_PAN.pdf",
    "│   ├── KA0142_KYC_GST_Certificate.pdf",
    "│   └── KA0142_Contacts.xlsx",
    "├── FY25-26\\",
    "│   ├── AC\\                               Accounts & book-keeping",
    "│   ├── GST\\                              Goods & Services Tax",
    "│   ├── IT\\                               Income Tax",
    "│   ├── ROC\\                              Registrar of Companies / MCA",
    "│   └── _SHARED\\                          Bank, loan, investment source docs",
    "├── FY26-27\\",
    "│   └── (same structure)",
    "└── FY27-28\\",
], title="Client → Year → Stream")

h1(doc, "4.  The Four Compliance Sub-Folders")

h2(doc, "4.1  AC — Accounts")
code_block(doc, [
    "AC\\",
    "├── 01_Purchases\\        (PUR_* files)",
    "├── 02_Sales\\            (SAL_* files)",
    "├── 03_Bank\\             (BNK_* files)",
    "├── 04_Loans\\            (LON_* files)",
    "├── 05_Investments\\      (INV_* files)",
    "├── 06_Journals\\         (manual vouchers, adjustments)",
    "├── 07_Tally\\            (import files & backups — see Document 4)",
    "│   ├── import\\",
    "│   └── backup\\",
    "└── 08_Working_Papers\\   (trial balance, schedules, reconciliations)",
])

h2(doc, "4.2  GST — Goods & Services Tax")
code_block(doc, [
    "GST\\",
    "├── Returns\\",
    "│   ├── GSTR1\\           (monthly/quarterly outward)",
    "│   ├── GSTR3B\\          (summary returns)",
    "│   └── GSTR9_9C\\        (annual return & reconciliation)",
    "├── Challans\\            (PMT-06 / cash ledger payments)",
    "├── Reco\\               (2A/2B vs books reconciliation)",
    "├── Notices\\            (ASMT, DRC, show-cause)",
    "└── Registration\\       (REG, amendments, LUT)",
])

h2(doc, "4.3  IT — Income Tax")
code_block(doc, [
    "IT\\",
    "├── Returns\\            (ITR forms by AY)",
    "├── Challans\\           (advance tax, self-assessment)",
    "├── TDS\\",
    "│   ├── Returns\\        (24Q/26Q/27Q)",
    "│   └── Certificates\\   (Form 16 / 16A)",
    "├── Computation\\        (income computation, tax workings)",
    "├── Notices\\            (143(1), 142(1), scrutiny)",
    "└── Form3CD_Audit\\      (tax-audit report & annexures)",
])

h2(doc, "4.4  ROC — Registrar of Companies / MCA")
code_block(doc, [
    "ROC\\",
    "├── Annual_Filing\\      (AOC-4, MGT-7, MGT-7A)",
    "├── Board_Meetings\\     (notices, minutes, attendance)",
    "├── AGM\\               (notice, minutes, resolutions)",
    "├── Event_Based\\        (DIR-12, SH-7, PAS-3, charges)",
    "├── Statutory_Registers\\(members, directors, charges)",
    "└── DSC_DIN\\           (digital signatures, DIN KYC)",
])

h1(doc, "5.  Shared Source Documents")
para(doc, "_SHARED holds raw source documents that feed more than one stream (a bank statement "
          "supports both AC and GST reconciliation). The bots place the master copy here and the "
          "stream folders hold processed/working copies.")
code_block(doc, [
    "_SHARED\\",
    "├── Bank\\               (BNK_STMT master copies, per account)",
    "│   ├── HDFC4421\\",
    "│   └── SBI9087\\",
    "├── Loans\\              (LON_* by lender)",
    "├── Investments\\        (INV_* by institution)",
    "└── Correspondence\\     (e-mails, letters, scanned post)",
])

h1(doc, "6.  Client Master Folder Organisation")
para(doc, "The _MASTER folder is the firm's single source of truth. It is read-only to staff and "
          "writable only by the Document Management Cell. The automation (Documents 3 & 4) loads "
          "these workbooks at the start of every run.")
table(doc,
    ["File", "Purpose", "Maintained by"],
    [
        ["master_mapping.xlsx", "Code → client / Teams / Tally lookups (Doc 1 §10 schema)", "DM Cell"],
        ["client_master.xlsx", "Full client register: contacts, due dates, services", "DM Cell"],
        ["code_registry.xlsx", "Allowed category/subtype/bank/institution short codes", "DM Cell"],
        ["retention_policy.xlsx", "Per-stream retention years & purge dates", "Partner"],
    ],
    widths=[1.9, 3.3, 1.4])

h3(doc, "6.1  client_master.xlsx — key columns")
table(doc,
    ["Column", "Description"],
    [
        ["client_code", "Primary key (KA####)"],
        ["entity_type", "Proprietor / Partnership / LLP / Pvt Ltd / Public"],
        ["services", "AC;GST;IT;ROC subset engaged"],
        ["gst_freq", "Monthly / Quarterly (QRMP)"],
        ["due_dates", "Linked due-date profile for reminders (Doc 3)"],
        ["relationship_partner", "Engagement partner / manager"],
        ["status", "Active / Dormant / Exited"],
    ],
    widths=[2.0, 4.5])

h1(doc, "7.  Folder Path Derivation Rule")
para(doc, "Given any compliant file name, the destination path is computed deterministically. "
          "This is the exact rule the ingestion bot applies.")
code_block(doc, [
    "INPUT : KA0142_TAX_GSTR_2026-04-30_GSTR3B-Apr26_001.pdf",
    "",
    "client   = KA0142",
    "category = TAX  ─┐",
    "subtype  = GSTR  │→  TAX+GSTR  ⇒  stream = GST, sub = Returns\\GSTR3B",
    "date     = 2026-04-30  ⇒  FY = FY26-27   (Apr 2026 → FY starting 2026)",
    "",
    "PATH = \\\\repo\\KA0142\\FY26-27\\GST\\Returns\\GSTR3B\\",
], title="Worked example")

table(doc,
    ["Category+SubType", "Stream", "Sub-folder"],
    [
        ["PUR_*", "AC", "01_Purchases"],
        ["SAL_*", "AC", "02_Sales"],
        ["BNK_*", "AC + _SHARED\\Bank", "03_Bank (working) / _SHARED (master)"],
        ["LON_*", "AC + _SHARED\\Loans", "04_Loans"],
        ["INV_*", "AC + _SHARED\\Investments", "05_Investments"],
        ["TAX_GSTR / GCHL", "GST", "Returns / Challans"],
        ["TAX_ITR / ICHL / TDS", "IT", "Returns / Challans / TDS"],
        ["TAX_ROC", "ROC", "Annual_Filing / Event_Based"],
        ["TAX_INTM", "GST/IT", "Notices (routed by reference)"],
    ],
    widths=[2.0, 1.9, 2.6])

callout(doc, "RETENTION",
    "FY folders older than the retention_policy.xlsx horizon are moved to \\\\repo\\_ARCHIVE\\ "
    "(read-only, compressed) rather than deleted. Statutory minimum is 8 years for IT and ROC.",
    fill=SH_BOX, accent=INFO)

doc.save("/home/user/followup/docs/Doc2_Folder_Hierarchy_Structure.docx")
print("Doc2 saved")
