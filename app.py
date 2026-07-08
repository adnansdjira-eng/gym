import os
from datetime import datetime, date
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'gym-secret-key-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', f"sqlite:///{os.path.join(BASE_DIR, 'gym.db')}"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')


# ------------------------- Models -------------------------

class MembershipPlan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    duration_days = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255))

    members = db.relationship('Member', backref='plan', lazy=True)


class Trainer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    specialty = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    email = db.Column(db.String(120))

    members = db.relationship('Member', backref='trainer', lazy=True)


class Member(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    gender = db.Column(db.String(10))
    join_date = db.Column(db.Date, default=date.today)
    plan_id = db.Column(db.Integer, db.ForeignKey('membership_plan.id'))
    trainer_id = db.Column(db.Integer, db.ForeignKey('trainer.id'))
    active = db.Column(db.Boolean, default=True)


# ------------------------- Auth helper -------------------------

def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        return view_func(*args, **kwargs)
    return wrapped


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('dashboard'))
        flash('Invalid username or password', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ------------------------- Dashboard -------------------------

@app.route('/')
@login_required
def dashboard():
    total_members = Member.query.count()
    active_members = Member.query.filter_by(active=True).count()
    total_trainers = Trainer.query.count()
    total_plans = MembershipPlan.query.count()
    recent_members = Member.query.order_by(Member.id.desc()).limit(5).all()
    return render_template(
        'index.html',
        total_members=total_members,
        active_members=active_members,
        total_trainers=total_trainers,
        total_plans=total_plans,
        recent_members=recent_members,
    )


# ------------------------- Members -------------------------

@app.route('/members')
@login_required
def members():
    all_members = Member.query.order_by(Member.id.desc()).all()
    return render_template('members.html', members=all_members)


@app.route('/members/add', methods=['GET', 'POST'])
@login_required
def add_member():
    plans = MembershipPlan.query.all()
    trainers = Trainer.query.all()
    if request.method == 'POST':
        member = Member(
            name=request.form.get('name'),
            email=request.form.get('email'),
            phone=request.form.get('phone'),
            gender=request.form.get('gender'),
            plan_id=request.form.get('plan_id') or None,
            trainer_id=request.form.get('trainer_id') or None,
            active=True,
        )
        db.session.add(member)
        db.session.commit()
        flash('Member added successfully', 'success')
        return redirect(url_for('members'))
    return render_template('add_member.html', plans=plans, trainers=trainers)


@app.route('/members/<int:member_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_member(member_id):
    member = Member.query.get_or_404(member_id)
    plans = MembershipPlan.query.all()
    trainers = Trainer.query.all()
    if request.method == 'POST':
        member.name = request.form.get('name')
        member.email = request.form.get('email')
        member.phone = request.form.get('phone')
        member.gender = request.form.get('gender')
        member.plan_id = request.form.get('plan_id') or None
        member.trainer_id = request.form.get('trainer_id') or None
        member.active = bool(request.form.get('active'))
        db.session.commit()
        flash('Member updated successfully', 'success')
        return redirect(url_for('members'))
    return render_template('add_member.html', member=member, plans=plans, trainers=trainers)


@app.route('/members/<int:member_id>/delete', methods=['POST'])
@login_required
def delete_member(member_id):
    member = Member.query.get_or_404(member_id)
    db.session.delete(member)
    db.session.commit()
    flash('Member removed', 'info')
    return redirect(url_for('members'))


# ------------------------- Trainers -------------------------

@app.route('/trainers')
@login_required
def trainers():
    all_trainers = Trainer.query.all()
    return render_template('trainers.html', trainers=all_trainers)


@app.route('/trainers/add', methods=['POST'])
@login_required
def add_trainer():
    trainer = Trainer(
        name=request.form.get('name'),
        specialty=request.form.get('specialty'),
        phone=request.form.get('phone'),
        email=request.form.get('email'),
    )
    db.session.add(trainer)
    db.session.commit()
    flash('Trainer added successfully', 'success')
    return redirect(url_for('trainers'))


@app.route('/trainers/<int:trainer_id>/delete', methods=['POST'])
@login_required
def delete_trainer(trainer_id):
    trainer = Trainer.query.get_or_404(trainer_id)
    db.session.delete(trainer)
    db.session.commit()
    flash('Trainer removed', 'info')
    return redirect(url_for('trainers'))


# ------------------------- Membership Plans -------------------------

@app.route('/plans')
@login_required
def plans():
    all_plans = MembershipPlan.query.all()
    return render_template('plans.html', plans=all_plans)


@app.route('/plans/add', methods=['POST'])
@login_required
def add_plan():
    plan = MembershipPlan(
        name=request.form.get('name'),
        duration_days=int(request.form.get('duration_days')),
        price=float(request.form.get('price')),
        description=request.form.get('description'),
    )
    db.session.add(plan)
    db.session.commit()
    flash('Plan added successfully', 'success')
    return redirect(url_for('plans'))


@app.route('/plans/<int:plan_id>/delete', methods=['POST'])
@login_required
def delete_plan(plan_id):
    plan = MembershipPlan.query.get_or_404(plan_id)
    db.session.delete(plan)
    db.session.commit()
    flash('Plan removed', 'info')
    return redirect(url_for('plans'))


# ------------------------- Startup -------------------------

def seed_data():
    if MembershipPlan.query.count() == 0:
        db.session.add_all([
            MembershipPlan(name='Basic', duration_days=30, price=29.99, description='Gym floor access'),
            MembershipPlan(name='Standard', duration_days=90, price=79.99, description='Gym + group classes'),
            MembershipPlan(name='Premium', duration_days=365, price=299.99, description='Full access + personal trainer'),
        ])
    if Trainer.query.count() == 0:
        db.session.add_all([
            Trainer(name='Alex Johnson', specialty='Strength Training', phone='555-0101', email='alex@gym.com'),
            Trainer(name='Priya Sharma', specialty='Yoga & Flexibility', phone='555-0102', email='priya@gym.com'),
        ])
    db.session.commit()


with app.app_context():
    db.create_all()
    seed_data()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
