"""Export a local, payment-free commerce backend starter."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED

def commerce_export():
    root=Path(__file__).resolve().parent
    output=BytesIO()
    with ZipFile(output,"w",ZIP_DEFLATED) as z:
        for name in ("commerce.py","catalogue.py","test_commerce.py","test_catalogue.py","COMMERCE.md"):
            z.writestr(name,(root/name).read_bytes())
        z.writestr("requirements.txt","pydantic>=2.9,<3\n")
        z.writestr("README.txt","Nexora commerce backend starter\nPython 3.10+\nInstall requirements in a virtual environment and run python -m unittest discover -v.\nContains catalogue validation, stock-aware estimates, tax, discounts and shipping. No storefront, persistent database, live payment, or production order processing. See COMMERCE.md before extending.\n")
    return output.getvalue()
