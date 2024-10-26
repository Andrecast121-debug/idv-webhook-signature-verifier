import pathlib
import sys

# lets `python examples/example.py` run from a fresh clone, no install needed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from webhook import verify_signature

result = verify_signature(
    '{"event":"verification.approved","id":"evt_123"}',
    'whsec_test_secret',
    't=1700000000,v1=849576c5df7ea672b19d61d2d27cded50ebb36809fb4ace31f4f7edb3c861139',
    1700000100,
)
print(result)
