from flask import Flask, request, jsonify
from configuration import Configuration
from flask_jwt_extended import JWTManager, jwt_required, get_jwt
from pymongo import MongoClient
from uuid import UUID
from json import loads
from redis import Redis
from bson import ObjectId
from time import strftime, gmtime
from threading import Thread

app = Flask(__name__)
app.config.from_object(Configuration)
jwt = JWTManager(app)

client = MongoClient(
    host       = app.config["MONGO_HOST"],
    port       = app.config["MONGO_PORT"],
    username   = app.config["MONGO_USERNAME"],
    password   = app.config["MONGO_PASSWORD"],
    authSource = "admin"
)

db = client[app.config["MONGO_DB"]]
assets_collection = db["assets"]

redis_client = Redis(
    host             = app.config["REDIS_HOST"],
    port             = app.config["REDIS_PORT"],
    decode_responses = True
)

import blockchain as bc

daemon = Thread(target=bc.poll_contracts, daemon=True)
daemon.start()

@app.route("/pending_orders", methods=["GET"])
@jwt_required()
def pending_orders():
    if get_jwt().get("role") != "director":
        return jsonify(msg="Missing Authorization Header"), 401

    orders = []
    for key in redis_client.scan_iter("order:*"):
        value = redis_client.get(key)
        orders.append(loads(value))

    return jsonify(orders=orders), 200

@app.route("/decision", methods=["POST"])
@jwt_required()
def decision():
    if get_jwt().get("role") != "director":
        return jsonify(msg="Missing Authorization Header"), 401

    data = request.get_json(silent=True) or {}

    uuid   = data.get("uuid")
    voters = data.get("voters")

    if not uuid:
        return jsonify(message="Field uuid is missing."), 400

    try:
        UUID(str(uuid), version=4)
    except:
        return jsonify(message="Invalid uuid."), 400

    order_key = f"order:{uuid}"
    order = redis_client.get(order_key)
    if not order:
        return jsonify(message="Invalid uuid."), 400

    if not voters:
        return jsonify(message="Field voters is missing."), 400

    for address in voters:
        if not bc.w3.is_address(address):
            return jsonify(message="Invalid voter address."), 400

    if len(voters) % 2 == 0:
        return jsonify(message="Even number of voters."), 400

    VotingContract = bc.w3.eth.contract(abi=bc.abi, bytecode=bc.bytecode)

    deployer_account = bc.w3.eth.accounts[0]

    tx_hash = VotingContract.constructor(voters).transact({"from": deployer_account})
    tx_receipt = bc.w3.eth.wait_for_transaction_receipt(tx_hash)
    contract_address = tx_receipt.contractAddress

    redis_client.set(f"contract:{contract_address}", order)
    redis_client.delete(order_key)

    contract = bc.w3.eth.contract(address=contract_address, abi=bc.abi)

    approve_tx = contract.functions.voteApprove().build_transaction({
        "from": voters[0],
        "gas": 2000000,
        "gasPrice": bc.w3.eth.gas_price
    })
    
    reject_tx = contract.functions.voteReject().build_transaction({
        "from": voters[0],
        "gas": 2000000,
        "gasPrice": bc.w3.eth.gas_price
    })

    return jsonify(approve_transaction=approve_tx, reject_transaction=reject_tx), 200

@app.route("/report", methods=["GET"])
@jwt_required()
def report():
    if get_jwt().get("role") != "director":
        return jsonify(msg="Missing Authorization Header"), 401

    report_cursor = assets_collection.aggregate([
        {
            "$unwind": "$categories"
        },
        {
            "$group": {
                "_id": "$categories",
                "spent": { "$sum": "$buying_price" },
                "earned": { "$sum": "$selling_price" }
            }
        },
        {
            "$project": {
                "_id": 0,
                "category": "$_id",
                "spent": 1,
                "earned": 1
            }
        },
        {
            "$sort": {
                "earned": -1,
                "spent": 1,
                "category": 1
            }
        }
    ])

    return jsonify(statistics=list(report_cursor)), 200
