from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, desc
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cellphone_plans.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class Carrier(db.Model):
    __tablename__ = 'carriers'
    carrier_id = db.Column(db.Integer, primary_key=True)
    carrier_name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    plans = db.relationship('Plan', backref='carrier', lazy=True, cascade='all, delete-orphan')

class Area(db.Model):
    __tablename__ = 'areas'
    area_id = db.Column(db.Integer, primary_key=True)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    coverage_rating = db.Column(db.Integer, default=5)
    plan_areas = db.relationship('PlanArea', backref='area', lazy=True, cascade='all, delete-orphan')

class Plan(db.Model):
    __tablename__ = 'plans'
    plan_id = db.Column(db.Integer, primary_key=True)
    plan_name = db.Column(db.String(150), nullable=False)
    carrier_id = db.Column(db.Integer, db.ForeignKey('carriers.carrier_id'), nullable=False)
    monthly_fee = db.Column(db.Float, nullable=False)
    free_minutes = db.Column(db.Integer, nullable=False)
    additional_rate = db.Column(db.Float, nullable=False)
    data_gb = db.Column(db.Integer, default=0)
    unlimited_data = db.Column(db.Boolean, default=False)
    unlimited_talk = db.Column(db.Boolean, default=False)
    unlimited_text = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    plan_areas = db.relationship('PlanArea', backref='plan', lazy=True, cascade='all, delete-orphan')
    purchases = db.relationship('Purchase', backref='plan', lazy=True)

class PlanArea(db.Model):
    __tablename__ = 'plan_areas'
    plan_area_id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('plans.plan_id'), nullable=False)
    area_id = db.Column(db.Integer, db.ForeignKey('areas.area_id'), nullable=False)

class Customer(db.Model):
    __tablename__ = 'customers'
    customer_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    city = db.Column(db.String(100))
    state = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    purchases = db.relationship('Purchase', backref='customer', lazy=True)

class Purchase(db.Model):
    __tablename__ = 'purchases'
    purchase_id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.customer_id'), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey('plans.plan_id'), nullable=False)
    purchase_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='Active')

# Routes
@app.route('/test-css')
def test_css():
    return render_template('test.html')

@app.route('/')
def index():
    # Get top 3 plans for homepage
    top_plans = db.session.query(Plan, func.count(Purchase.purchase_id).label('count'))\
        .outerjoin(Purchase).filter(Plan.is_active == True)\
        .group_by(Plan.plan_id).order_by(desc('count')).limit(3).all()
    return render_template('index.html', top_plans=top_plans)

@app.route('/browse')
def browse():
    carrier_filter = request.args.get('carrier', '')
    state_filter = request.args.get('state', '')
    max_price = request.args.get('max_price', type=float)
    
    query = Plan.query.filter_by(is_active=True)
    
    if carrier_filter:
        query = query.join(Carrier).filter(Carrier.carrier_name == carrier_filter)
    if state_filter:
        query = query.join(PlanArea).join(Area).filter(Area.state == state_filter)
    if max_price:
        query = query.filter(Plan.monthly_fee <= max_price)
    
    plans = query.distinct().all()
    carriers = Carrier.query.all()
    states = db.session.query(Area.state).distinct().all()
    
    return render_template('browse.html', plans=plans, carriers=carriers, 
                         states=[s[0] for s in states])

@app.route('/plan/<int:plan_id>')
def plan_detail(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    areas = db.session.query(Area).join(PlanArea).filter(PlanArea.plan_id == plan_id).all()
    return render_template('plan_detail.html', plan=plan, areas=areas)

@app.route('/purchase/<int:plan_id>', methods=['GET', 'POST'])
def purchase(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    
    if request.method == 'POST':
        if not plan.is_active:
            flash('This plan is no longer available.', 'error')
            return redirect(url_for('browse'))
        
        try:
            customer = Customer.query.filter_by(email=request.form.get('email')).first()
            if not customer:
                customer = Customer(
                    first_name=request.form.get('first_name'),
                    last_name=request.form.get('last_name'),
                    email=request.form.get('email'),
                    phone=request.form.get('phone'),
                    city=request.form.get('city'),
                    state=request.form.get('state')
                )
                db.session.add(customer)
                db.session.flush()  # Get customer_id without committing
            
            new_purchase = Purchase(customer_id=customer.customer_id, plan_id=plan_id)
            db.session.add(new_purchase)
            db.session.commit()
            
            flash(f'Successfully purchased {plan.plan_name}!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred. Please try again.', 'error')
            print(f"Error: {e}")  # For debugging
    
    return render_template('purchase.html', plan=plan)

@app.route('/admin')
def admin():
    plans = Plan.query.all()
    carriers = Carrier.query.all()
    areas = Area.query.all()
    customers = Customer.query.all()
    
    # Analytics queries
    popular_plans = db.session.query(
        Plan.plan_name, Carrier.carrier_name, func.count(Purchase.purchase_id).label('count')
    ).join(Purchase).join(Carrier).group_by(Plan.plan_id)\
     .order_by(desc('count')).limit(5).all()
    
    customers_by_state = db.session.query(
        Customer.state, func.count(Customer.customer_id).label('count')
    ).group_by(Customer.state).order_by(desc('count')).all()
    
    return render_template('admin.html', 
                         plans=plans, carriers=carriers, areas=areas, customers=customers,
                         popular_plans=popular_plans, customers_by_state=customers_by_state)

@app.route('/admin/plan', methods=['POST'])
def admin_plan():
    action = request.form.get('action')
    
    if action == 'add':
        plan = Plan(
            plan_name=request.form.get('plan_name'),
            carrier_id=request.form.get('carrier_id'),
            monthly_fee=float(request.form.get('monthly_fee')),
            free_minutes=int(request.form.get('free_minutes')),
            additional_rate=float(request.form.get('additional_rate')),
            data_gb=int(request.form.get('data_gb', 0)),
            unlimited_data='unlimited_data' in request.form,
            unlimited_talk='unlimited_talk' in request.form,
            unlimited_text='unlimited_text' in request.form
        )
        db.session.add(plan)
        flash('Plan added successfully!', 'success')
    
    elif action == 'update':
        plan = Plan.query.get(request.form.get('plan_id'))
        if plan:
            plan.monthly_fee = float(request.form.get('monthly_fee'))
            plan.is_active = 'is_active' in request.form
            flash('Plan updated successfully!', 'success')
    
    try:
        db.session.commit()
    except:
        db.session.rollback()
        flash('Error processing request.', 'error')
    
    return redirect(url_for('admin'))

@app.route('/admin/carrier', methods=['POST'])
def admin_carrier():
    carrier = Carrier(
        carrier_name=request.form.get('carrier_name'),
        description=request.form.get('description')
    )
    db.session.add(carrier)
    try:
        db.session.commit()
        flash('Carrier added successfully!', 'success')
    except:
        db.session.rollback()
        flash('Error adding carrier.', 'error')
    return redirect(url_for('admin'))

@app.route('/admin/area', methods=['POST'])
def admin_area():
    area = Area(
        city=request.form.get('city'),
        state=request.form.get('state'),
        coverage_rating=int(request.form.get('coverage_rating', 5))
    )
    db.session.add(area)
    try:
        db.session.commit()
        flash('Area added successfully!', 'success')
    except:
        db.session.rollback()
        flash('Error adding area.', 'error')
    return redirect(url_for('admin'))

def init_db():
    with app.app_context():
        db.create_all()
        if Carrier.query.first():
            return
        
        # Sample data
        carriers = [
            Carrier(carrier_name='Verizon', description='Americas largest network'),
            Carrier(carrier_name='AT&T', description='Fast nationwide coverage'),
            Carrier(carrier_name='T-Mobile', description='Un-carrier with perks'),
            Carrier(carrier_name='Sprint', description='Affordable coverage')
        ]
        db.session.bulk_save_objects(carriers)
        db.session.commit()
        
        areas = [
            Area(city='Pittsburgh', state='Pennsylvania', coverage_rating=5),
            Area(city='Philadelphia', state='Pennsylvania', coverage_rating=5),
            Area(city='New York', state='New York', coverage_rating=5),
            Area(city='Los Angeles', state='California', coverage_rating=5),
            Area(city='Chicago', state='Illinois', coverage_rating=4)
        ]
        db.session.bulk_save_objects(areas)
        db.session.commit()
        
        verizon = Carrier.query.filter_by(carrier_name='Verizon').first()
        att = Carrier.query.filter_by(carrier_name='AT&T').first()
        tmobile = Carrier.query.filter_by(carrier_name='T-Mobile').first()
        
        plans = [
            Plan(plan_name='Unlimited Plus', carrier_id=verizon.carrier_id, monthly_fee=80.0, 
                 free_minutes=0, additional_rate=0, unlimited_data=True, unlimited_talk=True, unlimited_text=True),
            Plan(plan_name='5GB Starter', carrier_id=verizon.carrier_id, monthly_fee=45.0, 
                 free_minutes=500, additional_rate=0.10, data_gb=5),
            Plan(plan_name='Unlimited Elite', carrier_id=att.carrier_id, monthly_fee=85.0, 
                 free_minutes=0, additional_rate=0, unlimited_data=True, unlimited_talk=True, unlimited_text=True),
            Plan(plan_name='Magenta MAX', carrier_id=tmobile.carrier_id, monthly_fee=70.0, 
                 free_minutes=0, additional_rate=0, unlimited_data=True, unlimited_talk=True, unlimited_text=True),
        ]
        db.session.bulk_save_objects(plans)
        db.session.commit()
        
        for plan in Plan.query.all():
            for area in Area.query.all()[:3]:
                plan_area = PlanArea(plan_id=plan.plan_id, area_id=area.area_id)
                db.session.add(plan_area)
        
        db.session.commit()
        print("Database initialized!")

if __name__ == '__main__':
    init_db()
    app.run(debug=True)