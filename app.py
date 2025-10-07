import hashlib
import json
import time
from dataclasses import dataclass, asdict
from typing import Any, Dict, List

from flask import Flask, jsonify, request


@dataclass
class Transaction:
    sender: str
    receiver: str
    amount: float


class Blockchain:
    def __init__(self, difficulty: int = 4) -> None:
        self.chain: List[Dict[str, Any]] = []
        self.current_transactions: List[Transaction] = []
        self.difficulty: int = difficulty

        # Create the genesis block
        self._create_block(nonce=0, previous_hash="1")

    @property
    def last_block(self) -> Dict[str, Any]:
        return self.chain[-1]

    def add_transaction(self, sender: str, receiver: str, amount: float) -> int:
        self.current_transactions.append(Transaction(sender=sender, receiver=receiver, amount=amount))
        return self.last_block["index"] + 1

    def mine(self) -> Dict[str, Any]:
        previous_hash = self.last_block["hash"]
        nonce = self._proof_of_work(previous_hash, self.current_transactions)
        block = self._create_block(nonce=nonce, previous_hash=previous_hash)
        return block

    def is_valid_chain(self) -> bool:
        if not self.chain:
            return True

        for idx in range(1, len(self.chain)):
            prev_block = self.chain[idx - 1]
            block = self.chain[idx]

            # Validate linkage
            if block.get("previous_hash") != prev_block.get("hash"):
                return False

            # Recalculate and validate block hash
            recalculated_hash = self._hash_block({k: v for k, v in block.items() if k != "hash"})
            if recalculated_hash != block.get("hash"):
                return False

            # Validate proof of work meets difficulty
            if not block.get("hash", "").startswith("0" * self.difficulty):
                return False

        return True

    # Internal helpers
    def _create_block(self, nonce: int, previous_hash: str) -> Dict[str, Any]:
        block_transactions = [asdict(t) for t in self.current_transactions]
        block: Dict[str, Any] = {
            "index": len(self.chain) + 1,
            "timestamp": time.time(),
            "transactions": block_transactions,
            "nonce": nonce,
            "previous_hash": previous_hash,
        }
        block_hash = self._hash_block(block)
        block["hash"] = block_hash

        self.current_transactions = []
        self.chain.append(block)
        return block

    def _proof_of_work(self, previous_hash: str, transactions: List[Transaction]) -> int:
        nonce = 0
        transactions_serialized = json.dumps([asdict(t) for t in transactions], sort_keys=True)
        while True:
            content = f"{previous_hash}|{transactions_serialized}|{nonce}".encode()
            block_hash = hashlib.sha256(content).hexdigest()
            if block_hash.startswith("0" * self.difficulty):
                return nonce
            nonce += 1

    @staticmethod
    def _hash_block(block_without_hash: Dict[str, Any]) -> str:
        # Ensure deterministic ordering for hashing
        block_string = json.dumps(block_without_hash, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(block_string.encode()).hexdigest()


app = Flask(__name__)
blockchain = Blockchain(difficulty=4)


@app.post("/transaction")
def create_transaction():
    try:
        data = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400

    required_fields = {"sender", "receiver", "amount"}
    if not isinstance(data, dict) or not required_fields.issubset(data):
        return jsonify({"error": "Missing fields: sender, receiver, amount"}), 400

    sender = data["sender"]
    receiver = data["receiver"]
    amount = data["amount"]

    # Basic validation
    if not isinstance(sender, str) or not isinstance(receiver, str):
        return jsonify({"error": "sender and receiver must be strings"}), 400
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return jsonify({"error": "amount must be a number"}), 400
    if amount <= 0:
        return jsonify({"error": "amount must be positive"}), 400

    index = blockchain.add_transaction(sender, receiver, amount)

    # Mine a new block that includes this transaction (demo simplicity)
    block = blockchain.mine()

    return jsonify({
        "message": "Transaction accepted and block mined",
        "block": block,
        "pending_block_index": index,
    }), 201


@app.get("/chain")
def get_chain():
    return jsonify({
        "length": len(blockchain.chain),
        "valid": blockchain.is_valid_chain(),
        "chain": blockchain.chain,
    }), 200


if __name__ == "__main__":
    # Run the Flask development server
    app.run(host="0.0.0.0", port=5000, debug=True)
