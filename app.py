from flask import Flask, render_template, request
import mysql.connector
import os
app = Flask(__name__)


def get_db():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "gateway01.ap-northeast-1.prod.aws.tidbcloud.com"),
        user=os.environ.get("DB_USER","edMUcgUpeboAuTR.root"),
        password=os.environ.get("DB_PASSWORD"),
        database=os.environ.get("DB_NAME", "bank"),
        port=int(os.environ.get("DB_PORT", 4000)),
        ssl_verify_cert=False,
        ssl_verify_identity=False
    )
try:
    db = get_db()
    cur = db.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS accounts (acc_no INT PRIMARY KEY, name VARCHAR(50), balance FLOAT)")
  
    cur.execute("CREATE TABLE IF NOT EXISTS users (name VARCHAR(50), email VARCHAR(100) PRIMARY KEY, password VARCHAR(100))")
    db.commit()
    db.close()
except Exception as e:
    print("DB Error:", e)

@app.route("/")
def home():
    return render_template("index.html", result="", accounts=None)

@app.route("/registration", methods=["GET", "POST"])
@app.route("/register", methods=["GET", "POST"])
def registration():
    if request.method == "GET":
        return render_template("registration.html", result="")
    name = request.form.get("name", "")
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    cpassword = request.form.get("cpassword") or request.form.get("confirm_password") or ""

    if password != cpassword:
        return render_template("registration.html", result="Error: Password and Confirm Password do not match!")
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE name=%s", (name,))
        if cur.fetchone():
            db.close()
            return render_template("registration.html", result="Error: User Already Registered! Please Login")
        cur.execute("INSERT INTO users (name, email, password) VALUES (%s,%s,%s)", (name, email, password))
        db.commit()
        db.close()
        return render_template("registration.html", result=f"Registration Successful! {name} - Now Login")
    except Exception as e:
        return render_template("registration.html", result=f"Error: {e}")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", result="")

    name = request.form.get("name", "")
    password = request.form.get("password", "")

    
    if name == "admin" and password == "Admin@123":
        return render_template("login.html", result="Login Successful! Welcome Admin", accounts=None)


    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE name=%s AND password=%s", (name, password))
        user = cur.fetchone()
        db.close()
        if user:
            return render_template("login.html", result=f"Login Successful! Welcome {name}", accounts=None)
        else:
            return render_template("index.html", result="Invalid username or password! Please Register First")
    except Exception as e:
        return render_template("login.html", result="MySQL Server is OFF! Please Start MySQL Service. Admin Login Only Works Now.")

@app.route("/createacc", methods=["GET", "POST"])
def createacc():
    if request.method == "GET":
        return render_template("createacc.html", result="")
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("INSERT INTO accounts VALUES (%s,%s,%s)", (request.form["acc_no"], request.form["name"], request.form["balance"]))
        db.commit()
        db.close()
        return render_template("createacc.html", result="Account Created Successfully!")
    except:
        return render_template("createacc.html", result="Error: Account Number Already Exists!")


@app.route("/deposit", methods=["GET", "POST"])
def deposit():
    if request.method == "GET":
        return render_template("deposit.html", result="")
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT balance FROM accounts WHERE acc_no=%s", (request.form["acc_no"],))
    row = cur.fetchone()
    if row:
        new_bal = row[0] + float(request.form["amount"])
        cur.execute("UPDATE accounts SET balance=%s WHERE acc_no=%s", (new_bal, request.form["acc_no"]))
        db.commit()
        db.close()
        return render_template("deposit.html", result=f"Amount Deposited Successfully! New Balance: {new_bal}")
    db.close()
    return render_template("deposit.html", result="Error: Account Not Found!")


@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if request.method == "GET":
        return render_template("withdraw.html", result="")
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT balance FROM accounts WHERE acc_no=%s", (request.form["acc_no"],))
    row = cur.fetchone()
    if row:
        if row[0] >= float(request.form["amount"]):
            new_bal = row[0] - float(request.form["amount"])
            cur.execute("UPDATE accounts SET balance=%s WHERE acc_no=%s", (new_bal, request.form["acc_no"]))
            db.commit()
            db.close()
            return render_template("withdraw.html", result=f"Amount Withdrawn Successfully! New Balance: {new_bal}")
        db.close()
        return render_template("withdraw.html", result="Error: Insufficient Balance!")
    db.close()
    return render_template("withdraw.html", result="Error: Account Not Found!")


@app.route("/blnsenqry", methods=["GET", "POST"])
@app.route("/balance_enquiry", methods=["GET", "POST"])
@app.route("/balance", methods=["GET", "POST"])

def blnsenqry():
    if request.method == "GET":
        return render_template("blnsenqry.html", result="", account=None)

    db = get_db()
    cur = db.cursor()

    cur.execute("SELECT * FROM accounts WHERE acc_no=%s", (request.form["acc_no"],))
    row = cur.fetchone()
    db.close()

    if row:
        return render_template("blnsenqry.html", result="Account Found!", account=row)
    return render_template("blnsenqry.html", result="Error: Account Not Found!", account=None)


@app.route("/displayall", methods=["GET", "POST"])
def displayall():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM accounts")
    rows = cur.fetchall()
    db.close()
    if rows:
        return render_template("dipsplayall.html", result="All Accounts Displayed!", accounts=rows)
    return render_template("dipsplayall.html", result="No Accounts Found!", accounts=None)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)