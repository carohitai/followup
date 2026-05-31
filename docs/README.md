# Document Management Guides

Four Word documents describing the firm's document-management and automation system,
plus the Python generators that produce them.

| # | Word file | Generator | Covers |
|---|-----------|-----------|--------|
| 1 | `Doc1_File_Nomenclature_Guide.docx` | `gen_doc1_nomenclature.py` | Naming conventions for purchase, sale, bank, loan, investment and tax documents, organised by category; master mapping file schema. |
| 2 | `Doc2_Folder_Hierarchy_Structure.docx` | `gen_doc2_folders.py` | Year-wise folder layout with AC / GST / IT / ROC sub-folders and client master folder organisation. |
| 3 | `Doc3_Workflow_Automation_Guide.docx` | `gen_doc3_workflow.py` | Flowcharts for document compression, batch processing (every 5 clients or 1 hour during peak 1st–20th), client reminder automation, and Teams + Nextel integration. Includes PowerShell for Teams ID extraction. |
| 4 | `Doc4_Tally_Automation_Guide.docx` | `gen_doc4_tally.py` | Step-by-step Tally automation with flowcharts and Claude prompts for document analysis, Tally import generation, MCP server creation and report extraction. |

The master mapping file structure and PowerShell snippets are threaded across all four
documents so the conventions stay consistent.

## Regenerating

```bash
pip install python-docx
cd docs
python3 gen_doc1_nomenclature.py
python3 gen_doc2_folders.py
python3 gen_doc3_workflow.py
python3 gen_doc4_tally.py
```

Shared styling, tables, code blocks and the flowchart renderer live in `_docgen.py`.
