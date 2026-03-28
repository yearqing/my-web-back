from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql
import hashlib

app = Flask(__name__)
CORS(app)

# ===================== 【只改这里】你的MySQL信息 =====================
DB_CONFIG = {
    "host": "8.137.197.239",
    "port": 3306,
    "user": "root",
    "password": "qnl200275",  # 改成你真实密码！
    "database": "user_db",
    "charset": "utf8mb4"
}

# 密码加密
def encrypt_password(password):
    return hashlib.md5(password.encode()).hexdigest()

# 健康检查
@app.route("/")
def index():
    return jsonify({"code":200,"msg":"后端服务运行中"})

# 注册
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    nickname = data.get("nickname", username)

    if not username or not password:
        return jsonify({"code":400,"msg":"用户名密码不能为空"}),400

    conn = None
    cursor = None
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
        if cursor.fetchone():
            return jsonify({"code":409,"msg":"用户名已存在"}),409

        pwd = encrypt_password(password)
        cursor.execute(
            "INSERT INTO users(username,password,nickname) VALUES(%s,%s,%s)",
            (username,pwd,nickname)
        )
        conn.commit()
        return jsonify({"code":200,"msg":"注册成功"})
    except Exception as e:
        return jsonify({"code":500,"msg":"数据库错误","error":str(e)}),500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# 登录
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"code":400,"msg":"用户名密码不能为空"}),400

    conn = None
    cursor = None
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        pwd = encrypt_password(password)
        cursor.execute(
            "SELECT id,username,nickname,avatar FROM users WHERE username=%s AND password=%s",
            (username,pwd)
        )
        user = cursor.fetchone()
        if not user:
            return jsonify({"code":401,"msg":"用户名或密码错误"}),401

        return jsonify({"code":200,"msg":"登录成功","user":user})
    except Exception as e:
        return jsonify({"code":500,"msg":"数据库错误","error":str(e)}),500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)