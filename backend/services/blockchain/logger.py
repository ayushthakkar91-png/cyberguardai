import os
import json
from web3 import Web3
from loguru import logger
from dotenv import load_dotenv

# Adjust path to backend/.env
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH)

RPC_URL = os.getenv("CHAIN_RPC_URL", "http://127.0.0.1:8545")
PRIVATE_KEY = os.getenv("CHAIN_PRIVATE_KEY")
CONTRACT_ADDRESS = os.getenv("CHAIN_CONTRACT_ADDRESS")
# Adjust path to where Hardhat artifacts are
ABI_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "smart-contracts", "artifacts", "contracts", "ThreatLog.sol", "ThreatLog.json")

class BlockchainLogger:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(RPC_URL))
        self.account = None
        self.contract = None
        
        if self.w3.is_connected():
            logger.info(f"Connected to Blockchain: {RPC_URL}")
            if PRIVATE_KEY:
                self.account = self.w3.eth.account.from_key(PRIVATE_KEY)
                logger.info(f"Account loaded: {self.account.address}")
            
            if CONTRACT_ADDRESS and os.path.exists(ABI_PATH):
                with open(ABI_PATH, "r") as f:
                    abi_json = json.load(f)
                contract_code = self.w3.eth.get_code(CONTRACT_ADDRESS)
                if not contract_code or contract_code == b"" or contract_code == "0x":
                    logger.error(f"No contract deployed at address {CONTRACT_ADDRESS}. Check deployment and network.")
                else:
                    checksum_address = self.w3.to_checksum_address(CONTRACT_ADDRESS)
                    self.contract = self.w3.eth.contract(address=checksum_address, abi=abi_json["abi"])
                    logger.info(f"Contract loaded: {checksum_address}")
            else:
                logger.warning("Contract address or ABI not found. Blockchain logging disabled.")
        else:
            logger.error("Failed to connect to Blockchain.")

    def log_event(self, event_id: str, event_hash: str, timestamp: int):
        if not self.contract or not self.account:
            logger.warning("Blockchain not ready, skipping log.")
            return None

        try:
            # Build transaction
            tx = self.contract.functions.logEvent(event_id, event_hash, timestamp).build_transaction({
                'from': self.account.address,
                'nonce': self.w3.eth.get_transaction_count(self.account.address),
                'gas': 200000,
                'gasPrice': self.w3.eth.gas_price
            })
            
            # Sign and send
            # Sign and send
            signed_tx = self.w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
            # Web3.py v7 uses snake_case for raw_transaction
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            # Return hash as hex string
            return receipt["transactionHash"].hex() if "transactionHash" in receipt else receipt.transaction_hash.hex()
        except Exception as e:
            logger.error(f"Blockchain Log Error: {e}")
            return None

    def get_event_hash(self, event_id: str):
        if not self.contract:
            return None
        try:
            return self.contract.functions.getEventHash(event_id).call()
        except Exception as e:
            logger.error(f"Blockchain Read Error: {e}")
            return None

blockchain_logger = BlockchainLogger()
