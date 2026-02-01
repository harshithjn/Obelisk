// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title AuditLog
 * @dev Immutable logging contract for AI audit records in the Obelisk framework
 * @notice This contract stores only hashes and metadata, never raw AI prompts/responses
 */
contract AuditLog {
    
    /**
     * @dev Struct to represent an AI audit record
     * @notice Only hashes are stored to maintain privacy while ensuring immutability
     */
    struct AuditRecord {
        bytes32 promptHash;      // Hash of the AI prompt (privacy-preserving)
        bytes32 responseHash;    // Hash of the AI response (privacy-preserving)
        address walletAddress;   // MetaMask wallet address (automatic via msg.sender)
        string modelVersion;     // AI model version identifier
        uint256 timestamp;       // Block timestamp (automatic via block.timestamp)
        uint256[] documentIds;   // Array of related document IDs
    }
    
    // Public array to store all audit records
    AuditRecord[] public auditRecords;
    
    /**
     * @dev Event emitted when a new audit record is logged
     * @param recordId The index of the newly created record
     * @param walletAddress The address that created the record
     * @param promptHash Hash of the prompt
     * @param responseHash Hash of the response
     * @param timestamp When the record was created
     */
    event AuditRecordLogged(
        uint256 indexed recordId,
        address indexed walletAddress,
        bytes32 promptHash,
        bytes32 responseHash,
        uint256 timestamp
    );
    
    /**
     * @dev Log a new AI audit record to the blockchain
     * @param _promptHash Hash of the AI prompt
     * @param _responseHash Hash of the AI response  
     * @param _modelVersion Version identifier of the AI model used
     * @param _documentIds Array of document IDs related to this audit
     * @notice Wallet address and timestamp are automatically captured
     */
    function logAuditRecord(
        bytes32 _promptHash,
        bytes32 _responseHash,
        string memory _modelVersion,
        uint256[] memory _documentIds
    ) public {
        // Create new audit record with automatic fields
        AuditRecord memory newRecord = AuditRecord({
            promptHash: _promptHash,
            responseHash: _responseHash,
            walletAddress: msg.sender,        // MetaMask wallet address
            modelVersion: _modelVersion,
            timestamp: block.timestamp,       // Current block timestamp
            documentIds: _documentIds
        });
        
        // Store the record on-chain
        auditRecords.push(newRecord);
        
        // Emit event for off-chain monitoring
        emit AuditRecordLogged(
            auditRecords.length - 1,  // Record ID (array index)
            msg.sender,
            _promptHash,
            _responseHash,
            block.timestamp
        );
    }
    
    /**
     * @dev Get the total number of audit records stored
     * @return The count of audit records
     */
    function getTotalRecords() public view returns (uint256) {
        return auditRecords.length;
    }
    
    /**
     * @dev Get a specific audit record by index
     * @param _recordId The index of the record to retrieve
     * @return The audit record at the specified index
     * @notice This function will revert if the record ID doesn't exist
     */
    function getAuditRecord(uint256 _recordId) public view returns (AuditRecord memory) {
        require(_recordId < auditRecords.length, "Record does not exist");
        return auditRecords[_recordId];
    }
}