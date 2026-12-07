import re
from pathlib import Path
from idp_engine import IDP

code = Path("maintenance.idp").read_text()
vocabulary, theory = code.split("theory T: V", 1)

rules = re.findall(
    r"// (R\d{2})[^\n]*\n(.*?\.)",
    theory,
    re.S,
)

print(f"Found {len(rules)} rules")

for name, rule in rules:
    try:
        IDP.from_str(vocabulary + "\ntheory T: V {\n" + rule + "\n}")
        print(f"{name}: OK")
    except Exception as e:
        print(f"{name}: FAILED - {e}")
