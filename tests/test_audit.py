import unittest
import time
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from audit_logger.hasher import generate_hash
from audit_logger.audit_logger import AuditLogger

class TestHasher(unittest.TestCase):
    def test_sha256_hashing(self):
        """Test that SHA-256 hashing is consistent and correct."""
        input_str = "test_string"
        # Known SHA-256 hash for "test_string"
        expected_hash = "4b641e9a923d1ea57e18fe41dcb543e2c4005c41ff210864a710b0fbb2654c11"
        
        self.assertEqual(generate_hash(input_str), expected_hash)

    def test_empty_input(self):
        """Test hashing empty string."""
        expected_hash = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        self.assertEqual(generate_hash(""), expected_hash)

    def test_none_input(self):
        """Test hashing None."""
        self.assertEqual(generate_hash(None), "")

    def test_non_string_input(self):
        """Test hashing non-string input (converts to string)."""
        input_int = 12345
        # sha256("12345")
        expected_hash = "5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5"
        self.assertEqual(generate_hash(input_int), expected_hash)

class TestAuditLogger(unittest.TestCase):
    def test_create_audit_record(self):
        """Test assembly of audit record."""
        user_id = "user_123"
        prompt = "What is Obelisk?"
        response = "Obelisk is an AI governance framework."
        model = "gpt-4"
        docs = ["doc_1", "doc_2"]
        timestamp = 1700000000.0

        record = AuditLogger.create_audit_record(
            user_id=user_id,
            prompt=prompt,
            response=response,
            model=model,
            documents_used=docs,
            timestamp=timestamp
        )

        self.assertEqual(record["user_hash"], generate_hash(user_id))
        self.assertEqual(record["prompt_hash"], generate_hash(prompt))
        self.assertEqual(record["response_hash"], generate_hash(response))
        self.assertEqual(record["model"], model)
        self.assertEqual(record["documents_used"], docs)
        self.assertEqual(record["timestamp"], timestamp)

    def test_default_timestamp(self):
        """Test that timestamp is generated if not provided."""
        record = AuditLogger.create_audit_record(
            user_id="u", prompt="p", response="r", model="m", documents_used=[]
        )
        self.assertIsInstance(record["timestamp"], float)
        self.assertAlmostEqual(record["timestamp"], time.time(), delta=1.0)

if __name__ == '__main__':
    unittest.main()
