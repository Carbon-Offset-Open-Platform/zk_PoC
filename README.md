# ZK Data — Zero-Knowledge Proof Data Object PoC

A proof-of-concept for creating and verifying structured data objects protected by zero-knowledge proofs. Data is split into public fields (readable by anyone) and claimed values protected by zk-proof predicates.

## Files

| File | Description |
|-----------|-------------|
| `create_zk_data.py` | Generates a ZK data object with claimed values and mock zk-proof metadata |
| `verify_zk_data.py` | Validates structure, predicates, and proof fields of a ZK data file |
| `demo_run.py` | End-to-end demo: generates data, saves to file, then verifies it |
| `tests/test_zk.py` | Pytest suite (47 tests) |
| `requirements.txt` | Dependencies (only pytest) |
| `zk-data.json` | Template file |
| `zk-data.example.json` | Filled-in example with mock data |

## Quick Start

```bash
# Activate the venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Generate and verify data in one step
python demo_run.py

# Or use the scripts independently:
python create_zk_data.py          # creates zk_data.json
python verify_zk_data.py          # verifies it

# Run the test suite:
pytest tests/
```

## How It Works

### `create_zk_data.generate_zk_data()`

Takes personal claims as arguments and returns a structured dict:

- **`public`** — openly readable values (wallet address, timestamp)
- **`proven`** — user claims backed by zk-predicate definitions (age ≥ 18, credit ≥ 700, KYC verified, income range)
- **`zk_proof`** — proof metadata (protocol, input hash, verification key, proof string)

In production, the `proof` field would come from a real SNARK/Circom prover, not the mock generation used here.

### `verify_zk_data.verify_data()`

Runs three layers of validation:

1. **Structure** — checks all required sections and fields exist
2. **Predicates** — verifies claimed values satisfy their zero-knowledge predicates (age ≥ 18, credit ≥ 700, KYC == verified)
3. **Proof** — checks the zk_proof section has valid hashes and proof string

Returns `True` if all checks pass, `False` otherwise.

## Adding Real Proofs

Replace `_generate_mock_proof()` in `create_zk_data.py` with a call to your ZK prover (e.g. snarkjs, circom, halo2, noir) to produce real zk-proof strings.
