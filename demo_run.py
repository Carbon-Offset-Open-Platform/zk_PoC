import json
from datetime import datetime
from create_zk_data import generate_zk_data, save_data
from verify_zk_data import main as verify


def main():
    print("=" * 50)
    print(f"ZK Data Test — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    # Step 1: Generate and save data
    print("\n[1/2] Generating ZK data object...")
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

    # Step 2: Verify data
    print("\n[2/2] Verifying generated data...")
    success = verify("zk_data.json")

    print("\n" + "=" * 50)
    if success:
        print("All checks passed ✓")
    else:
        print("Verification failed ✗")
    print("=" * 50)


if __name__ == "__main__":
    main()
