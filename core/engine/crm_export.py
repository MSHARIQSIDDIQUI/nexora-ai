from pathlib import Path
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED

def crm_starter():
    root=Path(__file__).resolve().parent
    out=BytesIO()
    with ZipFile(out,"w",ZIP_DEFLATED) as z:
        for name in ("crm.py","crm_quote.py","crm_report.py","crm_backup.py","commerce.py","test_crm.py"):
            z.write(root/name,name)
        z.writestr("requirements.txt","pydantic>=2.9,<3\npython-docx>=1.1,<2\nopenpyxl>=3.1,<4\n")
        z.writestr("README.txt","Nexora CRM developer starter\nPython 3.10+\nInstall dependencies in a virtual environment, then run python -m unittest discover -v.\nIncludes reusable SQLite CRM, quotation and draft invoice generation, reporting and backup modules.\nNo customer database, credentials, frontend, API server or authentication included. Not a standalone production application. Review security and client requirements before integration.\n")
    return out.getvalue()
