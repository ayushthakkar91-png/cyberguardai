// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract ThreatLog {
    struct Log {
        string eventId;
        string eventHash;
        uint256 timestamp;
    }

    mapping(string => Log) private logs;
    event EventLogged(string indexed eventId, string eventHash, uint256 timestamp);

    function logEvent(string memory eventId, string memory eventHash, uint256 timestamp) public {
        logs[eventId] = Log(eventId, eventHash, timestamp);
        emit EventLogged(eventId, eventHash, timestamp);
    }

    function getEventHash(string memory eventId) public view returns (string memory) {
        return logs[eventId].eventHash;
    }
}
