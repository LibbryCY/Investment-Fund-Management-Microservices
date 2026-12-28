from web3 import Web3
from app import app, redis_client, assets_collection
from solcx import compile_standard, install_solc
from json import loads
from time import strftime, gmtime, sleep
from bson import ObjectId

w3 = Web3(Web3.HTTPProvider(app.config.get("GANACHE_URL")))

#install_solc("0.8.18")
with open("voting.sol", "r") as file:
    voting_source = file.read()

compiled_sol = compile_standard({
    "language": "Solidity",
    "sources": {"voting.sol": {"content": voting_source}},
    "settings": {"outputSelection": {"*": {"*": ["abi", "metadata", "evm.bytecode", "evm.sourceMap"]}}}
}, solc_version="0.8.18")

contract_interface = compiled_sol["contracts"]["voting.sol"]["Voting"]
abi = contract_interface["abi"]
bytecode = contract_interface["evm"]["bytecode"]["object"]

def poll_contracts():
    while True:
        for key in redis_client.scan_iter("contract:*"):
            contract_address = key.split(":")[1]
            order_data = redis_client.get(key)
            
            try:
                contract = w3.eth.contract(address=contract_address, abi=abi)
                events = contract.events.VotingCompleted.get_logs(from_block=0)
                
                if len(events) > 0:
                    approved = events[0].args.isApproved
                    
                    if approved:
                        order_json = loads(order_data)
                        current_date = strftime("%Y-%m-%dT%H:%M:%SZ", gmtime())
                        
                        if order_json["order_type"] == "BUY":
                            new_asset = {
                                "name": order_json["name"],
                                "categories": order_json["categories"],
                                "buying_date": current_date,
                                "buying_price": order_json["buying_price"],
                                "info": order_json["info"]
                            }
                            assets_collection.insert_one(new_asset)
                        elif order_json["order_type"] == "SELL":
                            assets_collection.update_one(
                                {
                                    "_id": ObjectId(order_json["id"])
                                },
                                {
                                    "$set": {
                                        "selling_date": current_date,
                                        "selling_price": order_json["selling_price"]
                                    }
                                }
                            )
                    
                    redis_client.delete(key)
            except Exception as e:
                print(e)
                pass

        sleep(2)