import json
import time
import hashlib
from pathlib import Path

import pytest

from create_zk_data import generate_zk_data, save_data
from verify_zk_data import (
    load_data,
    validate_structure,
    validate_predicates,
    validate_proof,
    verify_data,
)


class TestGenerateZkData:
    def test_basic_generation(self):
        data = generate_zk_data(
            wallet_address="0x1234567890abcdef1234567890abcdef12345678",
            age=20,
            credit_score=720,
            income_min=50000,
            income_max=74999,
        )
        assert data["version"] == "1.0.0"
        assert data["public"]["wallet_address"] == "0x1234567890abcdef1234567890abcdef12345678"
        assert data["proven"]["age"]["claim"] == "20"
        assert data["proven"]["credit_score"]["claim"] == "720"
        assert "identity_hash" in data["proven"]
        assert "zk_proof" in data
        assert data["zk_proof"]["protocol"] == "snark"

    def test_timestamp_is_present(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=30,
            credit_score=650,
            income_min=30000,
            income_max=49999,
        )
        now = int(time.time())
        assert now - data["public"]["timestamp"] < 5

    def test_kyc_unverified(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=20,
            credit_score=720,
            income_min=50000,
            income_max=74999,
            kyc_verified=False,
        )
        assert data["proven"]["kyc_status"]["claim"] == "unverified"
        assert data["proven"]["kyc_status"]["zero_knowledge"] == "N/A"

    def test_kyc_verified(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=20,
            credit_score=720,
            income_min=50000,
            income_max=74999,
            kyc_verified=True,
        )
        assert data["proven"]["kyc_status"]["claim"] == "verified"
        assert data["proven"]["kyc_status"]["zero_knowledge"] == "verified_by_authority"

    def test_custom_protocol(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=20,
            credit_score=720,
            income_min=50000,
            income_max=74999,
            protocol="halo2",
        )
        assert data["zk_proof"]["protocol"] == "halo2"

    def test_custom_verification_key_id(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=20,
            credit_score=720,
            income_min=50000,
            income_max=74999,
            verification_key_id="custom_vk_abc123",
        )
        assert data["zk_proof"]["verification_key_id"] == "custom_vk_abc123"

    def test_custom_identity_hash(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=20,
            credit_score=720,
            income_min=50000,
            income_max=74999,
            identity_hash="my_custom_identity_hash_12345",
        )
        assert data["proven"]["identity_hash"] == "my_custom_identity_hash_12345"

    def test_public_input_hash_format(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=20,
            credit_score=720,
            income_min=50000,
            income_max=74999,
        )
        assert data["zk_proof"]["public_input_hash"].startswith("0x")
        # Should be 64 hex chars after 0x (sha256)
        hash_part = data["zk_proof"]["public_input_hash"][2:]
        assert len(hash_part) == 64

    def test_proof_format(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=20,
            credit_score=720,
            income_min=50000,
            income_max=74999,
        )
        assert data["zk_proof"]["proof"].startswith("0x")

    def test_income_range_claim_format(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=20,
            credit_score=720,
            income_min=100000,
            income_max=149999,
        )
        expected = "$100,000 - $149,999"
        assert data["proven"]["income_range"]["claim"] == expected

    def test_identity_hash_is_sha256_when_not_provided(self):
        data = generate_zk_data(
            wallet_address="0x0987654321fedcba0987654321fedcba09876543",
            age=20,
            credit_score=720,
            income_min=50000,
            income_max=74999,
        )
        expected_hash = hashlib.sha256("0x0987654321fedcba0987654321fedcba09876543".encode()).hexdigest()
        assert data["proven"]["identity_hash"] == expected_hash


class TestValidateStructure:
    def test_valid_structure(self):
        data = {
            "public": {
                "wallet_address": "0x123",
                "timestamp": 12345,
            },
            "proven": {
                "age": {"claim": "20"},
                "credit_score": {"claim": "700"},
                "identity_hash": "hash123",
                "income_range": {"claim": "test", "zero_knowledge": "test"},
                "kyc_status": {"claim": "verified", "zero_knowledge": "test"},
            },
            "zk_proof": {
                "protocol": "snark",
                "public_input_hash": "0xabc",
                "verification_key_id": "vk123",
                "proof": "0xproof123",
            },
        }
        errors = validate_structure(data)
        assert errors == []

    def test_missing_public_section(self):
        data = {
            "proven": {},
            "zk_proof": {},
        }
        errors = validate_structure(data)
        assert "Missing required section: 'public'" in errors

    def test_missing_proven_section(self):
        data = {
            "public": {},
            "zk_proof": {},
        }
        errors = validate_structure(data)
        assert "Missing required section: 'proven'" in errors

    def test_missing_proof_section(self):
        data = {
            "public": {},
            "proven": {},
        }
        errors = validate_structure(data)
        assert "Missing required section: 'zk_proof'" in errors

    def test_missing_public_fields(self):
        data = {
            "public": {"wallet_address": "0x123"},
            "proven": {},
            "zk_proof": {},
        }
        errors = validate_structure(data)
        assert "Missing public field: 'timestamp'" in errors

    def test_missing_proven_fields(self):
        data = {
            "public": {"wallet_address": "0x123", "timestamp": 12345},
            "proven": {},
            "zk_proof": {},
        }
        errors = validate_structure(data)
        assert "Missing proven field: 'age'" in errors
        assert "Missing proven field: 'credit_score'" in errors
        assert "Missing proven field: 'identity_hash'" in errors
        assert "Missing proven field: 'income_range'" in errors
        assert "Missing proven field: 'kyc_status'" in errors

    def test_missing_proof_fields(self):
        data = {
            "public": {"wallet_address": "0x123", "timestamp": 12345},
            "proven": {"age": {"claim": "20"}},
            "zk_proof": {},
        }
        errors = validate_structure(data)
        assert "Missing proof field: 'protocol'" in errors
        assert "Missing proof field: 'public_input_hash'" in errors
        assert "Missing proof field: 'verification_key_id'" in errors
        assert "Missing proof field: 'proof'" in errors


class TestValidatePredicates:
    def test_age_below_18(self):
        proven = {"age": {"claim": "15"}}
        errors, warnings = validate_predicates(proven)
        assert any("Age predicate failed" in e for e in errors)

    def test_age_above_18(self):
        proven = {"age": {"claim": "25"}}
        errors, warnings = validate_predicates(proven)
        assert not any("Age predicate failed" in e for e in errors)

    def test_age_boundary_18(self):
        proven = {"age": {"claim": "18"}}
        errors, warnings = validate_predicates(proven)
        assert not any("Age predicate failed" in e for e in errors)

    def test_credit_below_700(self):
        proven = {"credit_score": {"claim": "650"}}
        errors, warnings = validate_predicates(proven)
        assert any("Credit score predicate failed" in e for e in errors)

    def test_credit_700(self):
        proven = {"credit_score": {"claim": "700"}}
        errors, warnings = validate_predicates(proven)
        assert not any("Credit score predicate failed" in e for e in errors)

    def test_credit_above_700(self):
        proven = {"credit_score": {"claim": "850"}}
        errors, warnings = validate_predicates(proven)
        assert not any("Credit score predicate failed" in e for e in errors)

    def test_kyc_unverified(self):
        proven = {"kyc_status": {"claim": "unverified"}}
        errors, warnings = validate_predicates(proven)
        assert any("KYC predicate failed" in e for e in errors)

    def test_kyc_verified(self):
        proven = {"kyc_status": {"claim": "verified"}}
        errors, warnings = validate_predicates(proven)
        assert not any("KYC predicate failed" in e for e in errors)

    def test_kyc_verified_uppercase(self):
        proven = {"kyc_status": {"claim": "VERIFIED"}}
        errors, warnings = validate_predicates(proven)
        assert not any("KYC predicate failed" in e for e in errors)

    def test_income_warnings(self):
        proven = {
            "income_range": {"claim": "", "zero_knowledge": ""}
        }
        errors, warnings = validate_predicates(proven)
        assert any("Income range claim or zero_knowledge predicate is empty" in w for w in warnings)

    def test_empty_proven(self):
        errors, warnings = validate_predicates({})
        assert errors == []
        assert warnings == []

    def test_invalid_age_claim(self):
        proven = {"age": {"claim": "not_a_number"}}
        errors, warnings = validate_predicates(proven)
        assert any("Invalid age claim" in e for e in errors)

    def test_invalid_credit_claim(self):
        proven = {"credit_score": {"claim": "bad"}}
        errors, warnings = validate_predicates(proven)
        assert any("Invalid credit score claim" in e for e in errors)


class TestValidateProof:
    def test_valid_proof(self):
        proof = {
            "protocol": "snark",
            "public_input_hash": "0xabc123def456",
            "verification_key_id": "vk123",
            "proof": "0xproof456",
        }
        errors, warnings = validate_proof(proof)
        assert errors == []
        assert warnings == []

    def test_missing_protocol(self):
        proof = {
            "proof": "0xproof",
            "public_input_hash": "0xabc",
            "verification_key_id": "vk",
        }
        errors, warnings = validate_proof(proof)
        assert any("No protocol specified" in w for w in warnings)

    def test_missing_proof_value(self):
        proof = {
            "protocol": "snark",
            "public_input_hash": "0xabc",
        }
        errors, warnings = validate_proof(proof)
        assert any("Missing proof value" in e for e in errors)

    def test_proof_without_hex_prefix(self):
        proof = {
            "protocol": "snark",
            "public_input_hash": "0xabc",
            "verification_key_id": "vk",
            "proof": "abcdef",
        }
        errors, warnings = validate_proof(proof)
        assert any("does not start with '0x'" in w for w in warnings)

    def test_hash_without_hex_prefix(self):
        proof = {
            "protocol": "snark",
            "public_input_hash": "abc123",
            "verification_key_id": "vk",
            "proof": "0xproof",
        }
        errors, warnings = validate_proof(proof)
        assert any("does not start with '0x'" in w for w in warnings)

    def test_missing_public_input_hash(self):
        proof = {
            "protocol": "snark",
            "verification_key_id": "vk",
            "proof": "0xproof",
        }
        errors, warnings = validate_proof(proof)
        assert any("Missing public_input_hash" in e for e in errors)

    def test_empty_proof_section(self):
        errors, warnings = validate_proof({})
        assert any("Missing proof value" in e for e in errors)
        assert any("Missing public_input_hash" in e for e in errors)


class TestLoadData:
    def test_load_valid_file(self, tmp_path):
        test_file = tmp_path / "test_data.json"
        test_data = {"public": {"wallet_address": "0x123"}}
        with open(test_file, "w") as f:
            json.dump(test_data, f)

        loaded = load_data(str(test_file))
        assert loaded["public"]["wallet_address"] == "0x123"

    def test_load_missing_file(self):
        with pytest.raises(FileNotFoundError):
            load_data("nonexistent_file.json")

    def test_load_invalid_json(self, tmp_path):
        test_file = tmp_path / "invalid.json"
        with open(test_file, "w") as f:
            f.write("not valid json {[[")

        with pytest.raises(json.JSONDecodeError):
            load_data(str(test_file))


class TestSaveData:
    def test_save_data(self, tmp_path):
        data = {"test": "value"}
        filepath = str(tmp_path / "saved.json")
        save_data(data, filepath)
        with open(filepath) as f:
            loaded = json.load(f)
        assert loaded == data


class TestFullVerification:
    def test_verify_valid_data(self, tmp_path):
        data = generate_zk_data(
            wallet_address="0x1234567890abcdef1234567890abcdef12345678",
            age=25,
            credit_score=750,
            income_min=50000,
            income_max=74999,
            kyc_verified=True,
        )
        filepath = str(tmp_path / "valid_zk_data.json")
        with open(filepath, "w") as f:
            json.dump(data, f)

        result = verify_data(filepath)
        assert result is True

    def test_verify_below_age(self, tmp_path):
        data = generate_zk_data(
            wallet_address="0x1234567890abcdef1234567890abcdef12345678",
            age=17,
            credit_score=750,
            income_min=50000,
            income_max=74999,
            kyc_verified=True,
        )
        filepath = str(tmp_path / "below_age.json")
        with open(filepath, "w") as f:
            json.dump(data, f)

        result = verify_data(filepath)
        assert result is False

    def test_verify_low_credit_score(self, tmp_path):
        data = generate_zk_data(
            wallet_address="0x1234567890abcdef1234567890abcdef12345678",
            age=25,
            credit_score=600,
            income_min=50000,
            income_max=74999,
            kyc_verified=True,
        )
        filepath = str(tmp_path / "low_credit.json")
        with open(filepath, "w") as f:
            json.dump(data, f)

        result = verify_data(filepath)
        assert result is False

    def test_verify_unverified_kyc(self, tmp_path):
        data = generate_zk_data(
            wallet_address="0x1234567890abcdef1234567890abcdef12345678",
            age=25,
            credit_score=750,
            income_min=50000,
            income_max=74999,
            kyc_verified=False,
        )
        filepath = str(tmp_path / "unverified_kyc.json")
        with open(filepath, "w") as f:
            json.dump(data, f)

        result = verify_data(filepath)
        assert result is False

    def test_verify_invalid_file(self):
        result = verify_data("nonexistent.json")
        assert result is False
