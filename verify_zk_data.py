import json
import sys
from pathlib import Path


REQUIRED_SECTIONS = ["public", "proven", "zk_proof"]
REQUIRED_PUBLIC_FIELDS = ["wallet_address", "timestamp"]
REQUIRED_PROVEN_FIELDS = ["age", "credit_score", "identity_hash", "income_range", "kyc_status"]
REQUIRED_PROOF_FIELDS = ["protocol", "public_input_hash", "verification_key_id", "proof"]

ZERO_KNOWLEDGE_PREDICATES = {
    "age": lambda claim: int(claim) >= 18,
    "credit_score": lambda claim: int(claim) >= 700,
    "kyc_status": lambda claim: claim.lower() == "verified",
    "income_range": lambda claim: True,
}


def load_data(filepath: str) -> dict:
    """Load ZK data from a JSON file."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(path) as f:
        return json.load(f)


def validate_structure(data: dict) -> list[str]:
    """Check that the data has all required sections and fields."""
    errors = []

    for section in REQUIRED_SECTIONS:
        if section not in data:
            errors.append(f"Missing required section: '{section}'")

    if "public" in data:
        for field in REQUIRED_PUBLIC_FIELDS:
            if field not in data["public"]:
                errors.append(f"Missing public field: '{field}'")

    if "proven" in data:
        for field in REQUIRED_PROVEN_FIELDS:
            if field not in data["proven"]:
                errors.append(f"Missing proven field: '{field}'")

    if "zk_proof" in data:
        for field in REQUIRED_PROOF_FIELDS:
            if field not in data["zk_proof"]:
                errors.append(f"Missing proof field: '{field}'")

    return errors


def validate_predicates(proven: dict) -> tuple[list[str], list[str]]:
    """Validate that claimed values satisfy zero-knowledge predicates."""
    errors = []
    warnings = []

    # Age check
    if "age" in proven and "claim" in proven["age"]:
        try:
            age = int(proven["age"]["claim"])
            if age < 18:
                errors.append(f"Age predicate failed: {age} < 18")
        except ValueError:
            errors.append(f"Invalid age claim: '{proven['age']['claim']}'")

    # Credit score check
    if "credit_score" in proven and "claim" in proven["credit_score"]:
        try:
            score = int(proven["credit_score"]["claim"])
            if score < 700:
                errors.append(f"Credit score predicate failed: {score} < 700")
        except ValueError:
            errors.append(f"Invalid credit score claim: '{proven['credit_score']['claim']}'")

    # KYC check
    if "kyc_status" in proven and "claim" in proven["kyc_status"]:
        if proven["kyc_status"]["claim"].lower() != "verified":
            errors.append(f"KYC predicate failed: status is '{proven['kyc_status']['claim']}'")

    # Income range validation
    if "income_range" in proven:
        claim = proven["income_range"].get("claim", "")
        zk = proven["income_range"].get("zero_knowledge", "")
        if not claim or not zk:
            warnings.append("Income range claim or zero_knowledge predicate is empty")

    return errors, warnings


def validate_proof(proof_section: dict) -> tuple[list[str], list[str]]:
    """Validate the zk proof section structure and values."""
    errors = []
    warnings = []

    protocol = proof_section.get("protocol", "")
    if not protocol:
        warnings.append("No protocol specified in zk_proof")

    proof = proof_section.get("proof", "")
    if not proof:
        errors.append("Missing proof value")
    elif not proof.startswith("0x"):
        warnings.append("Proof does not start with '0x' prefix")

    pub_hash = proof_section.get("public_input_hash", "")
    if not pub_hash:
        errors.append("Missing public_input_hash")
    elif not pub_hash.startswith("0x"):
        warnings.append("public_input_hash does not start with '0x' prefix")

    return errors, warnings


def verify_data(filepath: str) -> bool:
    """Run all validations on the ZK data file."""
    print(f"Loading data from: {filepath}\n")

    try:
        data = load_data(filepath)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}")
        return False

    # Structure validation
    structure_errors = validate_structure(data)
    if structure_errors:
        print("=== STRUCTURE ERRORS ===")
        for err in structure_errors:
            print(f"  X {err}")
        return False
    else:
        print("X Structure: OK")

    # Predicate validation
    predicate_errors, predicate_warnings = validate_predicates(data.get("proven", {}))
    if predicate_errors:
        print("=== PREDICATE ERRORS ===")
        for err in predicate_errors:
            print(f"  X {err}")
    else:
        print("X Predicates: OK")

    if predicate_warnings:
        print("=== WARNINGS ===")
        for w in predicate_warnings:
            print(f"  ! {w}")

    # Proof validation
    proof_errors, proof_warnings = validate_proof(data.get("zk_proof", {}))
    if proof_errors:
        print("=== PROOF ERRORS ===")
        for err in proof_errors:
            print(f"  X {err}")
    else:
        print("X Proof structure: OK")

    if proof_warnings:
        print("=== WARNINGS ===")
        for w in proof_warnings:
            print(f"  ! {w}")

    all_ok = not predicate_errors and not proof_errors
    print()
    if all_ok:
        print("RESULT: Verification PASSED")
    else:
        print("RESULT: Verification FAILED")

    return all_ok


def main():
    filepath = sys.argv[1] if len(sys.argv) > 1 else "zk_data.json"
    success = verify_data(filepath)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
