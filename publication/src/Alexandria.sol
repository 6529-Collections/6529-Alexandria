// SPDX-License-Identifier: Apache-2.0
pragma solidity 0.8.37;

/// @notice Proposed Ethereum record for The Memes. No token or payment functions.
/// @dev The publisher attests to the bytes. Readers independently check both chains.
contract Alexandria {
    address public immutable publisher;
    address public constant COLLECTION = 0x33FD426905F149f8376e227d0C9D3340AaD17aF1;
    uint256 public latestCard = 593;
    mapping(uint256 => bytes32) public cites;
    mapping(uint256 => bytes) public pointer;
    mapping(bytes32 => uint256) public fundedBy;
    mapping(bytes32 => bytes) public manifest;
    mapping(bytes32 => bytes) public first;
    mapping(bytes32 => bytes) public completion;

    event Recorded(bytes32 indexed callDigest);
    event Published(uint256 indexed card, bytes32 indexed root, bytes32 indexed previous);
    event Completed(bytes32 indexed root);
    event Linked(uint256 indexed card, bytes32 indexed root);

    constructor(address authority) {
        require(authority != address(0));
        publisher = authority;
    }

    modifier record() {
        require(msg.sender == publisher);
        _;
        emit Recorded(sha256(msg.data));
    }

    function publish(uint256 card, bytes32 previous, bytes calldata data, bytes calldata anchor) external record {
        require(card == 593 || cites[card] != bytes32(0));
        require(cites[card] == previous);
        require(data.length > 0 && data.length <= 4096 && anchor.length > 0 && anchor.length <= 1024);
        bytes32 root = sha256(data);
        require(root != bytes32(0) && fundedBy[root] == 0);
        fundedBy[root] = card;
        manifest[root] = data;
        first[root] = anchor;
        emit Published(card, root, previous);
    }

    function seal(bytes32 root, bytes calldata evidence) external record {
        require(fundedBy[root] != 0 && completion[root].length == 0);
        require(evidence.length > 0 && evidence.length <= 2048);
        completion[root] = evidence;
        emit Completed(root);
    }

    function link(uint256 nextCard, bytes32 root, bytes calldata referenceData) external record {
        require(nextCard > latestCard && fundedBy[root] == latestCard);
        require(completion[root].length != 0);
        require(referenceData.length > 0 && referenceData.length <= 2048);
        latestCard = nextCard;
        cites[nextCard] = root;
        pointer[nextCard] = referenceData;
        emit Linked(nextCard, root);
    }
}
