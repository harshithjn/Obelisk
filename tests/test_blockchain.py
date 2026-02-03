import unittest
from unittest.mock import MagicMock, patch
from blockchain.blockchain import BlockchainManager

class TestBlockchainIntegration(unittest.TestCase):
    
    @patch('blockchain.blockchain.Web3')
    @patch('blockchain.blockchain.compile_source')
    def test_initialization(self, mock_compile, mock_web3):
        # Mock compilation
        mock_compile.return_value.popitem.return_value = (
            'AuditLogger', 
            {'abi': [], 'bin': '0x123'}
        )
        
        # Mock Web3 connection
        mock_w3_instance = MagicMock()
        mock_w3_instance.is_connected.return_value = True
        mock_web3.return_value = mock_w3_instance
        mock_web3.HTTPProvider.return_value = MagicMock()
        
        bm = BlockchainManager(rpc_url="http://fake:8545")
        self.assertTrue(bm.w3.is_connected())

    @patch('blockchain.blockchain.Web3')
    @patch('blockchain.blockchain.compile_source')
    def test_write_audit_log(self, mock_compile, mock_web3):
        # Setup mocks
        mock_compile.return_value.popitem.return_value = ('AuditLogger', {'abi': [], 'bin': '0x123'})
        mock_w3_instance = MagicMock()
        mock_w3_instance.is_connected.return_value = True
        mock_web3.return_value = mock_w3_instance
        
        bm = BlockchainManager()
        
        # Mock deployed contract
        bm.contract = MagicMock()
        bm.contract.functions.logAIInteraction.return_value.transact.return_value = b'\x00'*32
        mock_w3_instance.to_hex.return_value = "0x000000"
        
        record = {
            'prompt_hash': 'abc',
            'response_hash': 'def',
            'user_hash': '123',
            'model': 'gpt-4',
            'timestamp': 1000
        }
        
        tx_hash = bm.write_audit_log(record)
        self.assertEqual(tx_hash, "0x000000")
        
        # Verify function call
        bm.contract.functions.logAIInteraction.assert_called_with(
            'abc', 'def', '123', 'gpt-4', 1000
        )

if __name__ == '__main__':
    unittest.main()
