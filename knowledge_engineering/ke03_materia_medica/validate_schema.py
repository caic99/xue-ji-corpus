"""Independent schema validation; install jsonschema >=4.18 and run from any cwd."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
root=Path(__file__).resolve().parent
schema=json.loads((root/'schema.json').read_text(encoding='utf-8'))
data=json.loads((root/'data.json').read_text(encoding='utf-8'))
Draft202012Validator.check_schema(schema)
Draft202012Validator(schema,format_checker=FormatChecker()).validate(data)
print('KE03 JSON Schema: OK')
