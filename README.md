# Blockchain-based Payment Ledger (Demo)

A minimal proof-of-work blockchain implemented in Python with a Flask API. This is for educational purposes to demonstrate core cryptographic concepts only.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## API

- POST `/transaction`
  - Body (JSON): `{ "sender": "alice", "receiver": "bob", "amount": 12.5 }`
  - Mines a new block including the provided transaction. Returns the mined block.

- GET `/chain`
  - Returns the full chain, its length, and whether it validates locally.

## Notes
- Difficulty is set to 4 leading zeros by default. Adjust in `app.py`.
- This demo mines on each transaction for simplicity and does not handle networking or consensus.
