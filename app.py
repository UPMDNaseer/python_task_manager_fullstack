from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import sessionmaker, declarative_base
import jwt, datetime, os
from functools import wraps

SECRET_KEY = "mysecretkey"

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)

engine = create_engine("sqlite:///tasks.db", connect_args={"check_same_thread": False})
Session = sessionmaker(bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    password = Column(String(100), nullable=False)

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    completed = Column(Boolean, default=False)
    username = Column(String(100))

Base.metadata.create_all(bind=engine)

def token_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = None
        if "Authorization" in request.headers:
            token = request.headers["Authorization"].split(" ")[1]
        if not token:
            return jsonify({"message": "Token missing"}), 401
        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            user = data["sub"]
        except Exception as e:
            return jsonify({"message": "Invalid token", "error": str(e)}), 401
        return f(user, *args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/register", methods=["POST"])
def register():
    data = request.json
    db = Session()
    if db.query(User).filter_by(username=data["username"]).first():
        db.close()
        return jsonify({"message": "User exists"}), 400
    user = User(username=data["username"], password=data["password"])
    db.add(user); db.commit(); db.close()
    return jsonify({"message": "Registered"}), 201

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    db = Session()
    user = db.query(User).filter_by(username=data["username"], password=data["password"]).first()
    db.close()
    if not user:
        return jsonify({"message": "Invalid credentials"}), 401
    token = jwt.encode({
        "sub": user.username,
        "iat": datetime.datetime.utcnow().timestamp(),
        "exp": (datetime.datetime.utcnow() + datetime.timedelta(days=2)).timestamp()
    }, SECRET_KEY, algorithm="HS256")
    return jsonify({"token": token})

@app.route("/api/tasks", methods=["GET"])
@token_required
def get_tasks(username):
    db = Session()
    tasks = db.query(Task).filter_by(username=username).all()
    db.close()
    return jsonify([{"id":t.id,"title":t.title,"completed":t.completed} for t in tasks])

@app.route("/api/tasks", methods=["POST"])
@token_required
def add_task(username):
    data = request.json
    db = Session()
    t = Task(title=data["title"], completed=False, username=username)
    db.add(t); db.commit(); db.refresh(t); db.close()
    return jsonify({"id":t.id,"title":t.title,"completed":t.completed})

@app.route("/api/tasks/<int:id>", methods=["PUT"])
@token_required
def update_task(username, id):
    data = request.json
    db = Session()
    t = db.query(Task).filter_by(id=id, username=username).first()
    if not t:
        db.close()
        return jsonify({"message":"Not found"}),404
    t.title = data.get("title", t.title)
    t.completed = data.get("completed", t.completed)
    db.commit(); db.refresh(t); db.close()
    return jsonify({"id":t.id,"title":t.title,"completed":t.completed})

@app.route("/api/tasks/<int:id>", methods=["DELETE"])
@token_required
def delete_task(username, id):
    db = Session()
    t = db.query(Task).filter_by(id=id, username=username).first()
    if not t:
        db.close()
        return jsonify({"message":"Not found"}),404
    db.delete(t); db.commit(); db.close()
    return jsonify({"message":"Deleted"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
