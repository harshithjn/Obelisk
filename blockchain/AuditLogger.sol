// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title Obelisk Audit Logger
 * @dev Stores immutable AI interaction logs on the blockchain.
 * Optimized for gas efficiency by using events for data availability rather than storage where possible.
 */
contract AuditLogger {
    
    // Event to emit when an interaction is logged.
    // Indexing userHash and model allows for efficient off-chain filtering.
    event AIInteractionLogged(
        string indexed userHash,
        string indexed model,
        string promptHash,
        string responseHash,
        uint256 timestamp
    );

    struct Interaction {
        string promptHash;
        string responseHash;
        string userHash;
        string model;
        uint256 timestamp;
    }

    // Array to store interactions on-chain.
    // Note: In a high-throughput production system, we might only emit events to save gas,
    // but for this requirement, we will store them.
    Interaction[] public interactions;

    /**
     * @dev Logs an AI interaction to the blockchain.
     * @param _promptHash SHA-256 hash of the user's prompt.
     * @param _responseHash SHA-256 hash of the AI's response.
     * @param _userHash SHA-256 hash of the user's identifier.
     * @param _model Name/Version of the model used.
     * @param _timestamp Timestamp of the interaction.
     */
    function logAIInteraction(
        string calldata _promptHash,
        string calldata _responseHash,
        string calldata _userHash,
        string calldata _model,
        uint256 _timestamp
    ) external {
        // Create the interaction record
        Interaction memory newInteraction = Interaction({
            promptHash: _promptHash,
            responseHash: _responseHash,
            userHash: _userHash,
            model: _model,
            timestamp: _timestamp
        });

        // Store in state
        interactions.push(newInteraction);

        // Emit event for off-chain indexers
        emit AIInteractionLogged(
            _userHash,
            _model,
            _promptHash,
            _responseHash,
            _timestamp
        );
    }

    /**
     * @dev Returns the total number of logged interactions.
     */
    function getInteractionCount() external view returns (uint256) {
        return interactions.length;
    }

    /**
     * @dev Returns a specific interaction by index.
     */
    function getInteraction(uint256 _index) external view returns (
        string memory promptHash,
        string memory responseHash,
        string memory userHash,
        string memory model,
        uint256 timestamp
    ) {
        require(_index < interactions.length, "Index out of bounds");
        Interaction storage i = interactions[_index];
        return (i.promptHash, i.responseHash, i.userHash, i.model, i.timestamp);
    }
}
