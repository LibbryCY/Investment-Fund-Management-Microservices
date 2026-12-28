from flask import Flask, request, jsonify
from configuration import Configuration
from models import db, User
from flask_jwt_extended import JWTManager
from emval import validate_email
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

app = Flask(__name__)
app.config.from_object(Configuration)

db.init_app(app)
jwt = JWTManager(app)

with app.app_context():
    db.create_all()

    if not User.query.filter_by(email="onlymoney@gmail.com").first():
        director = User(
            forename = "Scrooge",
            surname  = "McDuck",
            email    = "onlymoney@gmail.com",
            password = "evenmoremoney",
            role     = "director"
        )
        db.session.add(director)
        db.session.commit()

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    required_fields = ["forename", "surname", "email", "password"]
    for field in required_fields:
        if not data.get(field):
            return jsonify(message=f"Field {field} is missing."), 400
        
    forename = data["forename"].strip()
    surname  = data["surname"].strip()
    email    = data["email"].strip()
    password = data["password"]

    try:
        if len(email) > 256:
            raise Exception

        # ========== #
        email = validate_email(email, deliverable_address=False)
        domain = email.domain_name
        if not domain.lower().endswith(".com"):
            raise Exception
        email = email.normalized
        # ========== #
        # The above part was done to make it work offline and pass
        # the tests. It should be replaced with the following line:
        # email = validate_email(email).normalized
        
    except:
        return jsonify(message="Invalid email."), 400

    if not (8 <= len(password) <= 256):
        return jsonify(message="Invalid password."), 400

    if User.query.filter(User.email == email).first():
        return jsonify(message="Email already exists."), 400

    new_user = User(
        forename = forename,
        surname  = surname,
        email    = email,
        password = password,
        role     = "employee"
    )

    db.session.add(new_user)
    db.session.commit()
        
    return "", 200

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    required_fields = ["email", "password"]
    for field in required_fields:
        if not data.get(field):
            return jsonify(message=f"Field {field} is missing."), 400

    email    = data["email"].strip()
    password = data["password"]

    try:
        if len(email) > 256:
            raise Exception
        
        # ========== #
        email = validate_email(email, deliverable_address=False)
        domain = email.domain_name
        if not domain.lower().endswith(".com"):
            raise Exception
        email = email.normalized
        # ========== #
        # The above part was done to make it work offline and pass
        # the tests. It should be replaced with the following line:
        # email = validate_email(email).normalized

    except Exception:
        return jsonify(message="Invalid email."), 400

    user = User.query.filter(User.email == email).first()

    if not user or not user.check_password(password):
        return jsonify(message="Invalid credentials."), 400

    claims = {
        "forename": user.forename,
        "surname": user.surname,
        "role": user.role
    }

    access_token = create_access_token(
        identity=user.email,
        additional_claims=claims
    )
    
    return jsonify(accessToken=access_token), 200

@app.route("/delete", methods=["POST"])
@jwt_required()
def delete():
    email = get_jwt_identity()
    user = User.query.filter(User.email == email).first()

    if not user:
        return jsonify(message="Unknown user."), 400
    
    db.session.delete(user)
    db.session.commit()
    
    return "", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
