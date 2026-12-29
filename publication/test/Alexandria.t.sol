// SPDX-License-Identifier: Apache-2.0
pragma solidity 0.8.37;

import {Alexandria} from "../src/Alexandria.sol";

interface Vm {
    function readFileBinary(string calldata name) external view returns (bytes memory);
    function prank(address sender) external;
    function expectRevert() external;
    function expectEmit(bool, bool, bool, bool, address) external;
}

contract AlexandriaTest {
    Vm constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));
    Alexandria registry;
    bytes32 constant ROOT = 0xafe98cecbcd7c389b42b472259057152bbe2d582280e1e6de23f72e34b22ecc2;
    event Recorded(bytes32 indexed callDigest);

    function setUp() public {
        registry = new Alexandria(address(this));
    }

    function replay(string memory file) private {
        bytes memory data = vm.readFileBinary(file);
        vm.expectEmit(true, false, false, true, address(registry));
        emit Recorded(sha256(data));
        (bool ok,) = address(registry).call(data);
        require(ok);
    }

    function testPythonCallsAndAnotherEdition() public {
        require(keccak256("Recorded(bytes32)") == 0x1e3d920cc3e9c01d8ecc147654a478715388948cba405fb04207fc9814eaf86a);
        replay("vectors/publish.bin");
        require(registry.fundedBy(ROOT) == 593 && sha256(registry.manifest(ROOT)) == ROOT);
        require(registry.first(ROOT).length > 0);
        replay("vectors/seal.bin");
        require(registry.completion(ROOT).length > 0);
        replay("vectors/link.bin");
        require(registry.cites(800) == ROOT);
        require(sha256(registry.pointer(800)) == sha256(vm.readFileBinary("vectors/card.json")));
        registry.publish(800, ROOT, "second", "first BTC");
        bytes32 second = sha256("second");
        registry.seal(second, "return BTC");
        registry.link(910, second, "third card");
        require(registry.cites(910) == second && registry.fundedBy(second) == 800);
    }

    function testOrderAndCorrections() public {
        bytes32 root = sha256("one");
        vm.expectRevert();
        registry.seal(root, "early");
        registry.publish(593, 0, "one", "first BTC");
        vm.expectRevert();
        registry.publish(593, 0, "one", "changed");
        vm.expectRevert();
        registry.link(800, root, "early");
        registry.seal(root, "return BTC");
        vm.expectRevert();
        registry.seal(root, "replacement");
        registry.link(800, root, "reference");
        vm.expectRevert();
        registry.link(801, root, "duplicate");
        vm.expectRevert();
        registry.publish(800, 0, "two", "wrong parent");
        vm.expectRevert();
        registry.publish(801, root, "two", "unknown card");
        registry.publish(593, 0, "correction", "new BTC");
        require(registry.cites(800) == root && registry.fundedBy(sha256("correction")) == 593);
    }

    function testAuthorityAndLimits() public {
        vm.expectRevert();
        new Alexandria(address(0));
        vm.expectRevert();
        vm.prank(address(1));
        registry.publish(593, 0, "one", "BTC");
        vm.expectRevert();
        registry.publish(593, 0, new bytes(4097), "BTC");
        vm.expectRevert();
        registry.publish(593, 0, "one", "");
    }
}
