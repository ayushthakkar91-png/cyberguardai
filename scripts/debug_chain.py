import os
import sys
import json
from web3 import Web3
from dotenv import load_dotenv

# Ensure backend can be imported
sys.path.append(os.getcwd())

# Load Env manually
load_dotenv("backend/.env")

RPC_URL = os.getenv("CHAIN_RPC_URL")
PRIVATE_KEY = os.getenv("CHAIN_PRIVATE_KEY")
CONTRACT_ADDRESS = os.getenv("CHAIN_CONTRACT_ADDRESS")

print(f"RPC: {RPC_URL}")
print(f"Contract: {CONTRACT_ADDRESS}")
# print(f"Key: {PRIVATE_KEY}") # Don't print private key

w3 = Web3(Web3.HTTPProvider(RPC_URL))
print(f"Connected: {w3.is_connected()}")

if not w3.is_connected():
    sys.exit(1)

account = w3.eth.account.from_key(PRIVATE_KEY)
print(f"Account: {account.address}")

# Load ABI
ABI_PATH = os.path.join("smart-contracts", "artifacts", "contracts", "ThreatLog.sol", "ThreatLog.json")
if not os.path.exists(ABI_PATH):
    print(f"ABI not found at {ABI_PATH}")
    sys.exit(1)

with open(ABI_PATH, "r") as f:
    abi_json = json.load(f)
    contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=abi_json["abi"])

print("Contract loaded.")

try:
    print("Building transaction...")
    nonce = w3.eth.get_transaction_count(account.address)
    print(f"Nonce: {nonce}")
    
    tx = contract.functions.logEvent("debug-id-1", "debug-hash-1", 123456).build_transaction({
        'from': account.address,
        'nonce': nonce,
        'gas': 200000,
        'gasPrice': w3.eth.gas_price,
        'chainId': 31337 
    })
    print("Transaction built.")
    
    signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    print("Transaction signed.")
    
    # Web3.py v7 uses snake_case
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    print(f"Sent! Hash: {tx_hash.hex()}")
    
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    print(f"Transaction mined! Block: {receipt.blockNumber}")
    # print(f"Receipt Hash: {receipt.transaction_hash.hex()}")
    
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
    import traceback
    traceback.print_exc()
