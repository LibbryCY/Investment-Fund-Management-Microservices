from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User (db.Model):
    __tablename__ = "users"

    id             = db.Column(db.Integer, primary_key = True)
    forename       = db.Column(db.String(256), nullable = False)
    surname        = db.Column(db.String(256), nullable = False)
    email          = db.Column(db.String(256), nullable = False)
    _password_hash = db.Column(db.String(256), nullable = False)
    role           = db.Column(db.String(16), nullable = False)

    def __init__(self, forename, surname, email, password, role):
        self.forename = forename
        self.surname  = surname
        self.email    = email
        self.password = password
        self.role     = role

    @property
    def password(self):
        raise AttributeError("Password is not a readable attribute.")

    @password.setter
    def password(self, plaintext_password):
        # Not checking if it's empty as that's done in the /register method.
        self._password_hash = generate_password_hash(plaintext_password)

    def check_password(self, plaintext_password):
        return self._password_hash and check_password_hash(self._password_hash, plaintext_password)

    def __repr__(self):
        return f"<Employee({self.id}) {self.forename}, {self.surname}, {self.email}, {self.role}>"
