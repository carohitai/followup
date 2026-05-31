"""Document 3 — Complete Workflow Document."""
from _docgen import *

doc = new_document()
add_footer(doc, "Kolte Associates · Document 3 · Workflow & Automation · Confidential — Internal Use Only")

cover(
    doc, "3",
    "Workflow & Automation Guide",
    "Compression, batch processing, client reminders and Teams / Nextel integration",
    {"Version": "1.0", "Effective": "01-Apr-2026", "Owner": "Automation Cell", "Review": "Quarterly"},
)

h1(doc, "1.  End-to-End Pipeline Overview")
para(doc, "Documents flow from a drop zone through compression, classification, batch processing "
          "and filing, while clients are reminded automatically and staff are notified through "
          "Microsoft Teams and the Nextel telephony/SMS gateway. The high-level pipeline:")

flow_box(doc, "START — document arrives (e-mail / scan / WhatsApp / upload)", "start")
flow_arrow(doc)
flow_box(doc, "Land in \\\\repo\\_INBOX\\00_raw", "io")
flow_arrow(doc)
flow_box(doc, "Compress & normalise (Stage A)", "process")
flow_arrow(doc)
flow_box(doc, "Classify & name per Document 1 grammar (Stage B)", "process")
flow_arrow(doc)
flow_box(doc, "Name valid?", "decision")
flow_branch(doc, "NO → _INBOX\\90_rejected + Teams alert", "YES ▼")
flow_arrow(doc)
flow_box(doc, "Queue for batch (Stage C)", "process")
flow_arrow(doc)
flow_box(doc, "File to derived path (Document 2 rule)", "process")
flow_arrow(doc)
flow_box(doc, "Notify staff (Teams) · update tracker · reminder if pending", "io")
flow_arrow(doc)
flow_box(doc, "END — filed & logged", "end")

# ---------------------------------------------------------------- Stage A compression
h1(doc, "2.  Stage A — Document Compression")
para(doc, "Compression keeps the repository lean and makes downstream Claude analysis (Document 4) "
          "fast and cheap, without losing OCR legibility.")
table(doc,
    ["Input", "Action", "Target"],
    [
        ["PDF > 2 MB", "Ghostscript /ebook downsample, 200 dpi", "≤ 1 MB, text-selectable"],
        ["JPG/PNG photo", "Re-encode 85% quality, max 2000px long edge", "≤ 600 KB"],
        ["Multi-page scan", "Merge to single PDF, deskew, auto-rotate", "1 PDF per document"],
        ["Office files", "Keep native; PDF render only for archive", "as-is"],
        ["Already optimised", "Skip (hash unchanged)", "no re-process"],
    ],
    widths=[1.6, 3.0, 1.9])

h3(doc, "2.1  Compression flow")
flow_box(doc, "Read file from 00_raw", "io")
flow_arrow(doc)
flow_box(doc, "Compute SHA-256 — seen before?", "decision")
flow_branch(doc, "YES → drop duplicate, log", "NO ▼")
flow_arrow(doc)
flow_box(doc, "Type? PDF / image / office", "decision")
flow_arrow(doc, "PDF")
flow_box(doc, "Ghostscript /ebook → OCR if no text layer", "process")
flow_arrow(doc)
flow_box(doc, "Write to _INBOX\\10_compressed, retain original 30 days", "io")

code_block(doc, [
    "# PDF compression (per file)",
    "gswin64c -sDEVICE=pdfwrite -dCompatibilityLevel=1.5 \\",
    "  -dPDFSETTINGS=/ebook -dNOPAUSE -dQUIET -dBATCH \\",
    "  -sOutputFile=\"10_compressed\\$name\" \"00_raw\\$name\"",
    "",
    "# OCR a scanned PDF that has no text layer",
    "ocrmypdf --skip-text --optimize 3 \"in.pdf\" \"out.pdf\"",
], title="Stage A — reference commands (PowerShell / CLI)")

# ---------------------------------------------------------------- Stage C batch logic
h1(doc, "3.  Stage C — Batch Processing Logic")
para(doc, "Classified files are not filed one-by-one. They accumulate in a queue and are flushed "
          "as a batch. The trigger is whichever comes first: 5 clients' worth of documents, or "
          "1 hour elapsed. During the peak filing window (the 1st to 20th of each month) the "
          "queue runs hot; outside that window it runs relaxed.")

table(doc,
    ["Parameter", "Peak (1st–20th)", "Off-peak (21st–month-end)"],
    [
        ["Flush on client count", "every 5 clients", "every 10 clients"],
        ["Flush on time", "every 1 hour", "every 4 hours"],
        ["Max queue age", "1 hour hard cap", "6 hours hard cap"],
        ["Worker concurrency", "4 parallel", "2 parallel"],
        ["Teams digest", "per batch", "twice daily"],
    ],
    widths=[2.1, 2.3, 2.3])

h3(doc, "3.1  Batch trigger flow")
flow_box(doc, "New classified file enters queue", "io")
flow_arrow(doc)
flow_box(doc, "Today between 1st and 20th?", "decision")
flow_branch(doc, "NO → off-peak thresholds", "YES → peak thresholds")
flow_arrow(doc)
flow_box(doc, "Distinct clients in queue ≥ N  (N=5 peak / 10 off-peak)?", "decision")
flow_branch(doc, "NO ▼", "YES → FLUSH")
flow_arrow(doc)
flow_box(doc, "Oldest item age ≥ T  (T=1h peak / 4h off-peak)?", "decision")
flow_branch(doc, "NO → keep waiting", "YES → FLUSH")
flow_arrow(doc, "FLUSH")
flow_box(doc, "Process batch: file all, update tracker, emit Teams digest", "process")
flow_arrow(doc)
flow_box(doc, "Clear queue, reset timer", "end")

code_block(doc, [
    "# Pseudocode for the batch controller (runs every minute)",
    "$peak = (Get-Date).Day -ge 1 -and (Get-Date).Day -le 20",
    "$N = if ($peak) {5}  else {10}      # client threshold",
    "$T = if ($peak) {60} else {240}     # minutes threshold",
    "",
    "$clients = ($queue | Select-Object -Expand ClientCode -Unique).Count",
    "$oldest  = ($queue | Measure-Object AgeMin -Maximum).Maximum",
    "",
    "if ($clients -ge $N -or $oldest -ge $T) { Invoke-BatchFlush $queue }",
], title="Batch decision — PowerShell")

# ---------------------------------------------------------------- Reminders
h1(doc, "4.  Client Reminder Automation")
para(doc, "When expected documents have not arrived, the system reminds the client automatically "
          "on an escalating schedule keyed to the due-date profile from client_master.xlsx "
          "(Document 2, §6.1). Reminders go out over the channel the client prefers, with staff "
          "notified on Teams and escalations dialled via Nextel.")

table(doc,
    ["Stage", "Trigger", "Channel", "Action"],
    [
        ["R1 Gentle", "T-7 days to due date", "E-mail + WhatsApp", "List of pending docs"],
        ["R2 Follow-up", "T-3 days", "WhatsApp + Teams ping", "Restate, attach checklist"],
        ["R3 Urgent", "T-1 day", "Nextel SMS", "Final request"],
        ["R4 Call", "Due date passed", "Nextel auto-dial → staff", "Voice follow-up"],
        ["R5 Escalate", "T+3 days", "Teams → partner", "Manager review"],
    ],
    widths=[1.3, 1.8, 1.9, 1.7])

h3(doc, "4.1  Reminder flow")
flow_box(doc, "Daily 08:00 — scan due-date profiles", "start")
flow_arrow(doc)
flow_box(doc, "For each client: required docs received?", "decision")
flow_branch(doc, "YES → mark complete", "NO ▼")
flow_arrow(doc)
flow_box(doc, "Compute days-to-due → select reminder stage R1–R5", "process")
flow_arrow(doc)
flow_box(doc, "Already sent this stage today?", "decision")
flow_branch(doc, "YES → skip", "NO ▼")
flow_arrow(doc)
flow_box(doc, "Send via channel (E-mail / WhatsApp / Nextel SMS / call)", "io")
flow_arrow(doc)
flow_box(doc, "Log to tracker + Teams thread; escalate at R5", "end")

# ---------------------------------------------------------------- Teams integration
h1(doc, "5.  Microsoft Teams Integration")
para(doc, "Each client maps to one Teams channel (teams_channel_id in master_mapping.xlsx). "
          "Batch digests, rejections and escalations are posted there via an Incoming Webhook / "
          "Graph API. To wire a client, the channel ID must first be extracted.")

h3(doc, "5.1  PowerShell — Teams ID extraction")
code_block(doc, [
    "# 1. Install & connect (one-time)",
    "Install-Module MicrosoftTeams -Scope CurrentUser -Force",
    "Connect-MicrosoftTeams",
    "",
    "# 2. Find the team (group) ID by display name",
    "$team = Get-Team -DisplayName 'Kolte - Clients'",
    "$team | Select-Object GroupId, DisplayName",
    "",
    "# 3. List channels and their IDs for that team",
    "Get-TeamChannel -GroupId $team.GroupId |",
    "    Select-Object DisplayName, Id |",
    "    Sort-Object DisplayName",
    "",
    "# 4. Export the full team+channel map to feed master_mapping.xlsx",
    "$rows = foreach ($t in Get-Team) {",
    "    foreach ($c in Get-TeamChannel -GroupId $t.GroupId) {",
    "        [pscustomobject]@{",
    "            TeamName    = $t.DisplayName",
    "            GroupId     = $t.GroupId",
    "            ChannelName = $c.DisplayName",
    "            ChannelId   = $c.Id        # 19:...@thread.tacv2",
    "        }",
    "    }",
    "}",
    "$rows | Export-Csv .\\teams_channel_map.csv -NoTypeInformation",
], title="Extract Team GroupId + ChannelId")

callout(doc, "MAPPING",
    "Paste teams_channel_map.csv ChannelId values into the teams_channel_id column of "
    "master_mapping.xlsx. The webhook poster resolves client_code → teams_channel_id at run time.",
    fill=SH_START, accent=SUCCESS)

code_block(doc, [
    "# Post a batch digest to a channel via Graph (app-only token)",
    "$body = @{ body = @{ contentType='html'; content=$digestHtml } } | ConvertTo-Json",
    "$uri  = \"https://graph.microsoft.com/v1.0/teams/$GroupId/channels/$ChannelId/messages\"",
    "Invoke-RestMethod -Method POST -Uri $uri -Headers $authHeader `",
    "    -ContentType 'application/json' -Body $body",
], title="Post a message to the resolved channel")

# ---------------------------------------------------------------- Nextel integration
h1(doc, "6.  Nextel Integration (Telephony / SMS)")
para(doc, "Nextel is the SMS and auto-dial gateway used for R3–R4 reminders and partner "
          "escalations. The reminder engine calls Nextel's REST endpoint with the client's "
          "registered mobile (from client_master.xlsx).")
table(doc,
    ["Use", "Nextel action", "Triggered by"],
    [
        ["Urgent SMS (R3)", "POST /sms/send", "T-1 day pending"],
        ["Auto-dial (R4)", "POST /voice/dial → bridge to staff", "Due date passed"],
        ["Delivery receipt", "GET /sms/status/{id}", "After each send"],
        ["Opt-out sync", "GET /contacts/optout", "Nightly"],
    ],
    widths=[1.7, 2.4, 2.2])

code_block(doc, [
    "# Send an urgent reminder SMS through Nextel",
    "$payload = @{",
    "    to       = $client.Mobile        # E.164, e.g. +9198...",
    "    senderId = 'KOLTEA'",
    "    template = 'REMINDER_R3'",
    "    vars     = @{ client=$client.ShortName; docs=$pendingList; due=$dueDate }",
    "} | ConvertTo-Json",
    "Invoke-RestMethod -Method POST -Uri 'https://api.nextel.local/v1/sms/send' `",
    "    -Headers @{ Authorization = \"Bearer $env:NEXTEL_TOKEN\" } `",
    "    -ContentType 'application/json' -Body $payload",
], title="Nextel SMS — PowerShell")

# ---------------------------------------------------------------- master mapping recap
h1(doc, "7.  Master Mapping Dependencies")
para(doc, "Every stage in this workflow reads master_mapping.xlsx (schema in Document 1 §10). "
          "The columns consumed here:")
table(doc,
    ["Column", "Consumed by"],
    [
        ["client_code / short_name", "Classification, filing, queue grouping"],
        ["teams_channel_id", "Teams digests, rejections, escalations (§5)"],
        ["category_codes", "Expected-document list for reminders (§4)"],
        ["folder_root", "Filing destination (§1, Document 2 rule)"],
    ],
    widths=[2.4, 4.0])
callout(doc, "FAIL-SAFE",
    "If a client_code is missing from master_mapping.xlsx, the file is routed to _INBOX\\90_rejected "
    "and a Teams alert is posted to the Automation Cell channel — nothing is filed under a guess.",
    fill="F5D4CF", accent=RGBColor(0x9A,0x21,0x27))

doc.save("/home/user/followup/docs/Doc3_Workflow_Automation_Guide.docx")
print("Doc3 saved")
