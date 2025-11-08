# Placeholder for PDF export (to implement in v0.2)
def export_pdf(realized_df, open_df, summary, out_path):
    # TODO: implement ReportLab PDF generation
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("PDF export placeholder\n")
        f.write(str(summary))
