from blockchain.blockchain import BlockchainManager
import sys

def main():
    try:
        # Initialize without private key (uses Ganache default account 0)
        # Assumes Ganache is running on localhost:8545
        bm = BlockchainManager(rpc_url="http://127.0.0.1:8545")
        
        print("Deploying AuditLogger contract...")
        address = bm.deploy_contract()
        print(f"Contract deployed at: {address}")
        
        # Save address to file for other services to use
        with open("contract_address.txt", "w") as f:
            f.write(address)
            
    except Exception as e:
        print(f"Deployment failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
