import hashlib

def generate_hash(data: str) -> str:
    """
    Generate a SHA-256 hash for the given string data.
    
    Args:
        data: The input string to hash.
        
    Returns:
        The hexadecimal representation of the SHA-256 hash.
        Returns empty string if input is None.
    """
    if data is None:
        return ""
        
    if not isinstance(data, str):
        data = str(data)
        
    return hashlib.sha256(data.encode('utf-8')).hexdigest()
