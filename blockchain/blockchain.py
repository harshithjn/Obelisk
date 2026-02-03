import json
import os
from typing import Dict, Any, List
from web3 import Web3
from solcx import compile_source, install_solc

# Install specific solc version if not available
try:
    install_solc('0.8.0')
except Exception:
    pass

class BlockchainManager:
    def __init__(self, rpc_url: str = "http://127.0.0.1:8545", private_key: str = None, contract_address: str = None):
        """
        Initialize the blockchain manager.
        
        Args:
            rpc_url: URL of the RPC provider (e.g., Ganache or Infura).
            private_key: Private key of the account to sign transactions.
            contract_address: Address of the deployed AuditLogger contract.
        """
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        
        if not self.w3.is_connected():
            raise ConnectionError(f"Failed to connect to blockchain at {rpc_url}")
            
        self.private_key = private_key
        if private_key:
            self.account = self.w3.eth.account.from_key(private_key)
            self.w3.eth.default_account = self.account.address
        else:
            # For local testing without private key (using first account)
            self.w3.eth.default_account = self.w3.eth.accounts[0]
            
        self.contract_address = contract_address
        self.contract = None
        
        # Load contract source to get ABI if not provided externally (simplified for this task)
        self._compile_contract()

    def _compile_contract(self):
        """Compiles the AuditLogger contract to get ABI and Bytecode."""
        contract_path = os.path.join(os.path.dirname(__file__), 'AuditLogger.sol')
        with open(contract_path, 'r') as f:
            source = f.read()
            
        compiled_sol = compile_source(
            source,
            output_values=['abi', 'bin'],
            solc_version='0.8.0'
        )
        
        contract_id, contract_interface = compiled_sol.popitem()
        self.abi = contract_interface['abi']
        self.bytecode = contract_interface['bin']
        
        if self.contract_address:
            self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.abi)

    def deploy_contract(self) -> str:
        """
        Deploys the AuditLogger contract to the blockchain.
        
        Returns:
            The address of the deployed contract.
        """
        AuditLogger = self.w3.eth.contract(abi=self.abi, bytecode=self.bytecode)
        
        # Build transaction
        tx_hash = AuditLogger.constructor().transact({'from': self.w3.eth.default_account})
        
        # Wait for receipt
        tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        self.contract_address = tx_receipt.contractAddress
        self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.abi)
        
        return self.contract_address

    def write_audit_log(self, audit_record: Dict[str, Any]) -> str:
        """
        Writes an audit record to the blockchain.
        
        Args:
            audit_record: Dictionary containing audit data.
            
        Returns:
            Transaction hash of the operation.
        """
        if not self.contract:
            raise ValueError("Contract not deployed or address not set.")
            
        # Ensure timestamp is integer
        timestamp = int(audit_record.get('timestamp', 0))
        
        tx_hash = self.contract.functions.logAIInteraction(
            audit_record['prompt_hash'],
            audit_record['response_hash'],
            audit_record['user_hash'],
            audit_record['model'],
            timestamp
        ).transact({'from': self.w3.eth.default_account})
        
        return self.w3.to_hex(tx_hash)

    def read_audit_logs(self) -> List[Dict[str, Any]]:
        """
        Reads all audit logs from the blockchain.
        
        Returns:
            List of audit records.
        """
        if not self.contract:
            raise ValueError("Contract not deployed or address not set.")
            
        count = self.contract.functions.getInteractionCount().call()
        logs = []
        
        for i in range(count):
            data = self.contract.functions.getInteraction(i).call()
            logs.append({
                'prompt_hash': data[0],
                'response_hash': data[1],
                'user_hash': data[2],
                'model': data[3],
                'timestamp': data[4]
            })
            
        return logs
