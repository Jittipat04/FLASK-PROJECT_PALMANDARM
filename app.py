from flask import Flask, render_template, request, redirect, session, flash, url_for
from flask_sqlalchemy import SQLAlchemy
from functools import wraps

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///statement.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'mysecretkey'
db = SQLAlchemy(app)

class Statement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    catagory = db.Column(db.String(50), nullable=False)

with app.app_context():
    db.create_all()

def quiz_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('quiz_passed'):
            flash('กรุณาตอบคำถามให้ถูกต้องก่อนเข้าใช้งาน', 'warning')
            return redirect(url_for('quiz'))
        return f(*args, **kwargs)
    return decorated_function

@app.template_filter()
def currencyFormat(value):
    value = float(value)
    return "{:,.2f}".format(value)

@app.route("/")
def quiz():
    return render_template("quiz.html")

@app.route("/check_answer", methods=['POST'])
def check_answer():
    answer = request.form.get('answer')
    if answer == 'ปลาช่อน':
        session['quiz_passed'] = True
        flash('คำตอบถูกต้อง! ยินดีต้อนรับ', 'success')
        return redirect(url_for('showData'))
    else:
        flash('คำตอบไม่ถูกต้อง ลองใหม่อีกครั้ง!', 'danger')
        return redirect(url_for('quiz'))

@app.route("/logout")
def logout():
    session.clear()
    flash('ออกจากระบบเรียบร้อยแล้ว', 'info')
    return redirect(url_for('quiz'))

@app.route("/add")
@quiz_required
def add():
    return render_template("index.html")

@app.route("/addStatement", methods=['POST'])
@quiz_required
def addStatement():
    date = request.form["date"]
    name = request.form["name"]
    amount = request.form["amount"]
    catagory = request.form["catagory"]
    statement = Statement(date=date, name=name, amount=amount, catagory=catagory)
    db.session.add(statement)
    db.session.commit()
    return redirect(url_for('showData'))

@app.route("/showData")
@quiz_required
def showData():
    statements = Statement.query.all()
    return render_template("statements.html", statements=statements)

@app.route("/delete/<int:id>")
@quiz_required
def deleteStatement(id):
    state = Statement.query.filter_by(id=id).first()
    db.session.delete(state)
    db.session.commit()
    return redirect(url_for('showData'))

@app.route("/edit/<int:id>")
@quiz_required
def editStatement(id):
    state = Statement.query.filter_by(id=id).first()
    return render_template("editForm.html", state=state)

@app.route("/updateStatement", methods=['POST'])
@quiz_required
def updateStatement():
    id = request.form["id"]
    date = request.form["date"]
    name = request.form["name"]
    amount = request.form["amount"]
    catagory = request.form["catagory"]
    state = Statement.query.filter_by(id=id).first()
    state.date = date
    state.name = name
    state.amount = amount
    state.catagory = catagory
    db.session.commit()
    return redirect(url_for('showData'))

if __name__ == "__main__":
    app.run(debug=True)
