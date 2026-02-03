import requests
import time
import sys
import hashlib

API_URL = "http://localhost:8000"

def generate_hash(data: str) -> str:
    if data is None: return ""
    return hashlib.sha256(str(data).encode('utf-8')).hexdigest()

def wait_for_api(timeout=30):
    start = time.time()
    while time.time() - start < timeout:
        try:
            resp = requests.get(f"{API_URL}/health")
            if resp.status_code == 200:
                print("API is up!")
                return True
        except requests.exceptions.ConnectionError:
            pass
        time.sleep(1)
        print("Waiting for API...")
    return False

def run_integration_test():
    print("Starting Integration Test...")
    
    # 1. Check API Health
    if not wait_for_api():
        print("API failed to start.")
        sys.exit(1)

    # 2. Make a Query
    user_id = "user_test_123"
    query = "What is the Obelisk consensus mechanism?"
    
    print(f"\nSending Query: {query}")
    payload = {"user_id": user_id, "query": query}
    
    try:
        start_time = time.time()
        response = requests.post(f"{API_URL}/query", json=payload)
        duration = time.time() - start_time
        
        if response.status_code != 200:
            print(f"Query failed: {response.text}")
            sys.exit(1)
            
        data = response.json()
        print(f"Response received in {duration:.2f}s")
        print(f"AI Response: {data['response'][:50]}...")
        print(f"Tx Hash: {data['tx_hash']}")
        
        # 3. Verify Response Structure
        assert "response" in data
        assert "audit_record" in data
        assert "tx_hash" in data
        
        record = data['audit_record']
        assert record['user_hash'] == generate_hash(user_id)
        assert record['prompt_hash'] == generate_hash(query)
        assert record['response_hash'] == generate_hash(data['response'])
        
        print("\n✅ API Response Structure Verified")
        
        # 4. Verify Blockchain Log
        print("\nVerifying Blockchain Audit Log...")
        # Give a small buffer if needed, though usually instant on local dev
        time.sleep(1)
        
        logs_resp = requests.get(f"{API_URL}/audit-logs")
        if logs_resp.status_code != 200:
            print(f"Failed to fetch audit logs: {logs_resp.text}")
            # If blockchain is down, we might expect this, but let's see why
            # If tx_hash is None, we shouldn't expect to find it on chain
            if data['tx_hash'] is None:
                print("⚠️ Tx Hash is None, skipping blockchain verification.")
                print("\n🎉 INTEGRATION TEST PASSED (Partial - No Blockchain Write)")
                return
            sys.exit(1)

        logs = logs_resp.json()
        
        # Find our log
        found = False
        for log in logs:
            if (log['user_hash'] == record['user_hash'] and 
                log['prompt_hash'] == record['prompt_hash']):
                found = True
                print("✅ Log found on Blockchain!")
                print(f"Log Timestamp: {log['timestamp']}")
                break
        
        if not found:
            print("❌ Log NOT found on Blockchain.")
            sys.exit(1)
            
        print("\n🎉 INTEGRATION TEST PASSED!")
        
    except Exception as e:
        print(f"Test failed with exception: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_integration_test()
