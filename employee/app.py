from flask import Flask, request, jsonify
from configuration import Configuration
from flask_jwt_extended import JWTManager, jwt_required, get_jwt
from pymongo import MongoClient
from uuid import uuid4
from json import dumps
from redis import Redis
from bson import ObjectId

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

@app.route("/search", methods=["POST"])
@jwt_required()
def search():
    if get_jwt().get("role") != "employee":
        return jsonify(msg="Missing Authorization Header"), 401

    data = request.get_json(silent=True) or {}

    name         = data.get("name")
    category     = data.get("category")
    buying_date  = data.get("buying_date")
    selling_date = data.get("selling_date")
    info_filters = data.get("info_filters") or []

    query = {}

    if name:
        query["name"] = { "$regex": name }

    if category:
        query["categories"] = category

    if buying_date:
        query["buying_date"] = { "$gte": buying_date }

    if selling_date:
        query["selling_date"] = { "$lte": selling_date }

    for filter in info_filters:
        field = f"info.{filter["field"]}"
        op    = f"${filter["operator"]}"

        if field in query:
            query[field][op] = filter["value"]
        else:
            query[field] = { op: filter["value"] }

    assets_cursor = assets_collection.find(query)
    assets_result = []

    for asset in assets_cursor:
        asset_data = {
            "id": str(asset["_id"]),
            "name": asset.get("name"),
            "categories": asset.get("categories", []),
            "buying_date": asset.get("buying_date"),
            "buying_price": asset.get("buying_price"),
            "info": asset.get("info", {})
        }
        if "selling_date" in asset and "selling_price" in asset:
            asset_data["selling_date"] = asset["selling_date"]
            asset_data["selling_price"] = asset["selling_price"]

        assets_result.append(asset_data)

    return jsonify(assets=assets_result), 200

@app.route("/create_buy_order", methods=["POST"])
@jwt_required()
def create_buy_order():
    if get_jwt().get("role") != "employee":
        return jsonify(msg="Missing Authorization Header"), 401

    data = request.get_json(silent=True) or {}

    name         = data.get("name")
    categories   = data.get("categories")
    buying_price = data.get("buying_price")
    info         = data.get("info")

    if not name:
        return jsonify(message=f"Field name is missing."), 400

    if categories is None:
        return jsonify(message=f"Field categories is missing."), 400

    if buying_price is None:
        return jsonify(message=f"Field buying_price is missing."), 400

    if info is None:
        return jsonify(message=f"Field info is missing."), 400

    if not isinstance(categories, list) or len(categories) == 0:
        return jsonify(message="Categories list is empty."), 400

    if not isinstance(buying_price, (int, float)) or buying_price <= 0:
        return jsonify(message="Invalid buying price."), 400

    order_data = {
        "uuid": str(uuid4()),
        "order_type": "BUY",
        "name": name,
        "categories": categories,
        "buying_price": buying_price,
        "info": info
    }

    redis_client.set(f"order:{order_data["uuid"]}", dumps(order_data))

    return "", 200

@app.route("/create_sell_order", methods=["POST"])
@jwt_required()
def create_sell_order():
    if get_jwt().get("role") != "employee":
        return jsonify(msg="Missing Authorization Header"), 401

    data = request.get_json(silent=True) or {}

    id            = data.get("id")
    selling_price = data.get("selling_price")

    if not id:
        return jsonify(message=f"Field id is missing."), 400

    if selling_price is None:
        return jsonify(message=f"Field selling_price is missing."), 400
    
    try:
        asset_id = ObjectId(id)
        asset = assets_collection.find_one({ "_id": asset_id })
        if not asset:
            raise Exception
    except:
        return jsonify(message="Invalid id."), 400

    if not isinstance(selling_price, (int, float)) or selling_price <= 0:
        return jsonify(message="Invalid selling price."), 400

    order_data = {
        "uuid": str(uuid4()),
        "order_type": "SELL",
        "id": id,
        "selling_price": selling_price
    }
    
    redis_client.set(f"order:{order_data["uuid"]}", dumps(order_data))

    return "", 200
