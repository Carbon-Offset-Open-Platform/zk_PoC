import json
import hashlib
import time
from pathlib import Path
from datetime import datetime


def generate_zk_data(
    wallet_address: str,
    age: int,
    credit_score: int,
    income_min: float,
    income_max: float,
    kyc_verified: bool = True,
    protocol: str = "snark",
    verification_key_id: str = "vk_v1_mainnet_0xabcdef1234567890",
    identity_hash: str = None,
) -> dict:
    """Generate a ZK data object with mock/real values."""

    identity_hash = identity_hash or hashlib.sha256(wallet_address.encode()).hexdigest()

    proof_hash_input = f"{wallet_address}:{age}:{credit_score}:{identity_hash}"
    public_input_hash = hashlib.sha256(proof_hash_input.encode()).hexdigest()

    proof_string = _generate_mock_proof(proof_hash_input)

    data = {
        "$schema": "https://example.com/zk-data-schema/v1",
        "version": "1.0.0",
        "public": {
            "wallet_address": wallet_address,
            "timestamp": int(time.time()),
            "schema_version": "v1.0",
        },
        "proven": {
            "age": {
                "claim": str(age),
                "zero_knowledge": f"age >= 18",
            },
            "credit_score": {
                "claim": str(credit_score),
                "zero_knowledge": "score >= 700",
            },
            "identity_hash": identity_hash,
            "income_range": {
                "claim": f"${income_min:,.0f} - ${income_max:,.0f}",
                "zero_knowledge": f">= {income_min}, < {income_max}",
            },
            "kyc_status": {
                "claim": "verified" if kyc_verified else "unverified",
                "zero_knowledge": "verified_by_authority" if kyc_verified else "N/A",
            },
        },
        "zk_proof": {
            "protocol": protocol,
            "public_input_hash": f"0x{public_input_hash}",
            "verification_key_id": verification_key_id,
            "proof": f"0x{proof_string}",
        },
    }

    return data


def _generate_mock_proof(public_input_hash: str) -> str:
    """Generate a deterministic mock proof string from the input hash.
    In production, this would be replaced with a real ZK proof generation call."""
    return hashlib.sha256(public_input_hash.encode()).hexdigest() * 2


def save_data(data: dict, filepath: str = "zk_data.json") -> None:
    """Save the ZK data object to a JSON file."""
    path = Path(filepath)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"ZK data saved to: {path}")


def main():
    data = generate_zk_data(
        wallet_address="0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
        age=25,
        credit_score=750,
        income_min=75000,
        income_max=100000,
        kyc_verified=True,
    )

    print(json.dumps(data, indent=2))
    save_data(data)


if __name__ == "__main__":
    main()
