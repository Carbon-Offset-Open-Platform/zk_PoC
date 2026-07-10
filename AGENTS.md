# AGENTS.md

## Project

Zero-knowledge proof data object PoC. Creates and verifies structured JSON with public fields, claimed values (age, credit, KYC, income), and mock zk-proof metadata.

## Setup

```bash
source venv/bin/activate        # Required - no system Python
pip install -r requirements.txt # Only pytest
```

## Commands

```bash
# Run all tests (47 tests)
pytest tests/

# Run a single test
pytest tests/test_zk.py::TestGenerateZkData::test_basic_generation

# End-to-end demo (generates + verifies)
python demo_run.py

# Generate data only
python create_zk_data.py    # outputs zk_data.json

# Verify data only
python verify_zk_data.py [file]  # defaults to zk_data.json
```

## Architecture

- `create_zk_data.py` - `generate_zk_data()` builds the data dict, `_generate_mock_proof()` creates deterministic mock proofs
- `verify_zk_data.py` - Three validation layers: structure, predicates, proof format
- `tests/test_zk.py` - Single test file with class-based organization

## Predicates

Validation enforces:
- `age >= 18`
- `credit_score >= 700`
- `kyc_status == "verified"`

Modify `ZERO_KNOWLEDGE_PREDICATES` in `verify_zk_data.py` and corresponding checks in `validate_predicates()`.

## Files

- `zk_data.json` - Generated output (gitignored)
- `zk-data.example.json` - Reference example with mock data
