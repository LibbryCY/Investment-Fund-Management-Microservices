pragma solidity ^0.8.18;

contract Voting {
    mapping(address => bool) public allowedVoters;
    mapping(address => bool) public hasVoted;

    event VotingCompleted(bool isApproved);

    uint public approveVotes;
    uint public rejectVotes;
    uint public majority;
    bool public votingEnded;

    constructor(address[] memory _voters) {
        for(uint i = 0; i < _voters.length; i++) {
            allowedVoters[_voters[i]] = true;
        }
        majority = (_voters.length / 2) + 1;
    }

    modifier allowedToVote { require(allowedVoters[msg.sender], "Invalid address."); _; }
    modifier notVoted      { require(!hasVoted[msg.sender],     "Already voted.");   _; }
    modifier notEnded      { require(!votingEnded,              "Voting ended.");    _; }

    function voteApprove() external allowedToVote notVoted notEnded {
        hasVoted[msg.sender] = true;
        approveVotes++;

        if (approveVotes >= majority) {
            votingEnded = true;
            emit VotingCompleted(true);
        }
    }

    function voteReject() external allowedToVote notVoted notEnded {
        hasVoted[msg.sender] = true;
        rejectVotes++;

        if (rejectVotes >= majority) {
            votingEnded = true;
            emit VotingCompleted(false);
        }
    }

    function vote(bool approve) external allowedToVote notVoted notEnded {
        hasVoted[msg.sender] = true;

        if (approve) approveVotes++;
        else         rejectVotes++;

        if (approveVotes >= majority || rejectVotes >= majority) {
            votingEnded = true;
            emit VotingCompleted(approveVotes >= majority);
        }

    }
}