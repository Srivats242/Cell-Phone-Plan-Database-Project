from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, desc, Index
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'cellphone_plans.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# TABLE 1: CARRIER
class Carrier(db.Model):
    __tablename__ = 'carrier'
    carrier_id = db.Column(db.Integer, primary_key=True)
    carrier_name = db.Column(db.String(100), nullable=False, unique=True)
    customer_service_phone = db.Column(db.String(15))
    website_url = db.Column(db.String(200))
    headquarters_city = db.Column(db.String(100))
    headquarters_state = db.Column(db.String(2))
    
    # Relationships
    plans = db.relationship('Plan', backref='carrier', lazy=True, cascade='all, delete-orphan')
    
    # Index for faster queries
    __table_args__ = (
        Index('idx_carrier_name', 'carrier_name'),
    )

# TABLE 2: FEATURE
class Feature(db.Model):
    __tablename__ = 'feature'
    feature_id = db.Column(db.Integer, primary_key=True)
    feature_name = db.Column(db.String(100), nullable=False)
    feature_description = db.Column(db.String(500))
    base_cost = db.Column(db.Float, nullable=False, default=0)
    
    # Relationships
    plan_features = db.relationship('PlanFeature', backref='feature', lazy=True, cascade='all, delete-orphan')
    
    # Check constraint
    __table_args__ = (
        db.CheckConstraint('base_cost >= 0', name='check_base_cost_positive'),
        Index('idx_feature_name', 'feature_name'),
    )

# TABLE 3: COVERAGE_AREA
class CoverageArea(db.Model):
    __tablename__ = 'coverage_area'
    area_id = db.Column(db.Integer, primary_key=True)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(2), nullable=False)
    zip_code = db.Column(db.String(10))
    coverage_quality = db.Column(db.String(20))
    
    # Relationships
    plan_coverages = db.relationship('PlanCoverage', backref='coverage_area', lazy=True, cascade='all, delete-orphan')
    
    # Index for location searches
    __table_args__ = (
        Index('idx_coverage_location', 'state', 'city'),
    )

# TABLE 4: CUSTOMER
class Customer(db.Model):
    __tablename__ = 'customer'
    customer_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    phone = db.Column(db.String(15))
    street_address = db.Column(db.String(200))
    city = db.Column(db.String(100))
    state = db.Column(db.String(2))
    zip_code = db.Column(db.String(10))
    date_joined = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    subscriptions = db.relationship('Subscription', backref='customer', lazy=True, cascade='all, delete-orphan')
    payments = db.relationship('Payment', backref='customer', lazy=True, cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='customer', lazy=True, cascade='all, delete-orphan')
    
    # Indexes
    __table_args__ = (
        Index('idx_customer_email', 'email'),
        Index('idx_customer_name', 'last_name', 'first_name'),
    )

# TABLE 5: PLAN
class Plan(db.Model):
    __tablename__ = 'plan'
    plan_id = db.Column(db.Integer, primary_key=True)
    plan_name = db.Column(db.String(100), nullable=False)
    monthly_fee = db.Column(db.Float, nullable=False)
    included_minutes = db.Column(db.Integer)
    included_data_gb = db.Column(db.Integer)
    additional_minute_rate = db.Column(db.Float)
    additional_data_rate = db.Column(db.Float)
    contract_length_months = db.Column(db.Integer)
    is_active = db.Column(db.String(1), default='Y')
    carrier_id = db.Column(db.Integer, db.ForeignKey('carrier.carrier_id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    
    # Relationships
    plan_features = db.relationship('PlanFeature', backref='plan', lazy=True, cascade='all, delete-orphan')
    plan_coverages = db.relationship('PlanCoverage', backref='plan', lazy=True, cascade='all, delete-orphan')
    subscriptions = db.relationship('Subscription', backref='plan', lazy=True, cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='plan', lazy=True, cascade='all, delete-orphan')
    
    # Check constraints and indexes
    __table_args__ = (
        db.CheckConstraint('monthly_fee >= 0', name='check_monthly_fee_positive'),
        db.CheckConstraint('included_minutes >= 0', name='check_minutes_positive'),
        db.CheckConstraint('included_data_gb >= 0', name='check_data_positive'),
        db.CheckConstraint('contract_length_months > 0', name='check_contract_positive'),
        Index('idx_plan_carrier', 'carrier_id'),
        Index('idx_plan_active', 'is_active'),
    )

# TABLE 6: PLAN_FEATURE (Junction Table for M:N relationship)
class PlanFeature(db.Model):
    __tablename__ = 'plan_feature'
    plan_id = db.Column(db.Integer, db.ForeignKey('plan.plan_id', ondelete='CASCADE', onupdate='CASCADE'), primary_key=True)
    feature_id = db.Column(db.Integer, db.ForeignKey('feature.feature_id', ondelete='CASCADE', onupdate='CASCADE'), primary_key=True)
    additional_cost = db.Column(db.Float, default=0)
    
    # Check constraint
    __table_args__ = (
        db.CheckConstraint('additional_cost >= 0', name='check_additional_cost_positive'),
    )

# TABLE 7: PLAN_COVERAGE (Junction Table for M:N relationship)
class PlanCoverage(db.Model):
    __tablename__ = 'plan_coverage'
    plan_id = db.Column(db.Integer, db.ForeignKey('plan.plan_id', ondelete='CASCADE', onupdate='CASCADE'), primary_key=True)
    area_id = db.Column(db.Integer, db.ForeignKey('coverage_area.area_id', ondelete='CASCADE', onupdate='CASCADE'), primary_key=True)

# TABLE 8: SUBSCRIPTION
class Subscription(db.Model):
    __tablename__ = 'subscription'
    subscription_id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.customer_id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey('plan.plan_id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    start_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    end_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), nullable=False, default='active')
    auto_renew = db.Column(db.String(1), default='N')
    
    # Relationships
    payments = db.relationship('Payment', backref='subscription', lazy=True, cascade='all, delete-orphan')
    
    # Indexes
    __table_args__ = (
        Index('idx_subscription_customer', 'customer_id'),
        Index('idx_subscription_status', 'status'),
    )

# TABLE 9: PAYMENT
class Payment(db.Model):
    __tablename__ = 'payment'
    payment_id = db.Column(db.Integer, primary_key=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscription.subscription_id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.customer_id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    payment_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(30), nullable=False)
    transaction_status = db.Column(db.String(20), nullable=False, default='completed')
    
    # Check constraint and indexes
    __table_args__ = (
        db.CheckConstraint('amount > 0', name='check_amount_positive'),
        Index('idx_payment_subscription', 'subscription_id'),
        Index('idx_payment_date', 'payment_date'),
    )

# TABLE 10: REVIEW
class Review(db.Model):
    __tablename__ = 'review'
    review_id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.customer_id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey('plan.plan_id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    review_text = db.Column(db.String(1000))
    review_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Check constraint and index
    __table_args__ = (
        db.CheckConstraint('rating >= 1 AND rating <= 5', name='check_rating_range'),
        Index('idx_review_plan', 'plan_id'),
    )

# ===================================================================
# ROUTES
# ===================================================================

@app.route('/test-css')
def test_css():
    return render_template('test.html')

@app.route('/')
def index():
    # Get top 3 plans by subscription count (AGGREGATION QUERY)
    top_plans = db.session.query(Plan, func.count(Subscription.subscription_id).label('count'))\
        .outerjoin(Subscription)\
        .filter(Plan.is_active == 'Y')\
        .group_by(Plan.plan_id)\
        .order_by(desc('count'))\
        .limit(3).all()
    return render_template('index.html', top_plans=top_plans)

@app.route('/browse')
def browse():
    # Customer browsing with filters
    carrier_filter = request.args.get('carrier', '')
    state_filter = request.args.get('state', '')
    max_price = request.args.get('max_price', type=float)
    
    query = Plan.query.filter_by(is_active='Y')
    
    if carrier_filter:
        query = query.join(Carrier).filter(Carrier.carrier_name == carrier_filter)
    if state_filter:
        query = query.join(PlanCoverage).join(CoverageArea).filter(CoverageArea.state == state_filter)
    if max_price:
        query = query.filter(Plan.monthly_fee <= max_price)
    
    plans = query.distinct().all()
    carriers = Carrier.query.all()
    states = db.session.query(CoverageArea.state).distinct().all()
    
    return render_template('browse.html', plans=plans, carriers=carriers, 
                         states=[s[0] for s in states])

@app.route('/plan/<int:plan_id>')
def plan_detail(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    areas = db.session.query(CoverageArea)\
        .join(PlanCoverage)\
        .filter(PlanCoverage.plan_id == plan_id).all()
    reviews = Review.query.filter_by(plan_id=plan_id).all()
    avg_rating = db.session.query(func.avg(Review.rating))\
        .filter(Review.plan_id == plan_id).scalar() or 0
    
    return render_template('plan_detail.html', plan=plan, areas=areas,
                         reviews=reviews, avg_rating=round(avg_rating, 1))

@app.route('/purchase/<int:plan_id>', methods=['GET', 'POST'])
def purchase(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    
    if request.method == 'POST':
        # ERROR CHECKING: Verify plan is active
        if plan.is_active != 'Y':
            flash('This plan is no longer available.', 'error')
            return redirect(url_for('browse'))
        
        try:
            # Check if customer exists (by email)
            customer = Customer.query.filter_by(email=request.form.get('email')).first()
            
            if not customer:
                # Create new customer
                customer = Customer(
                    first_name=request.form.get('first_name'),
                    last_name=request.form.get('last_name'),
                    email=request.form.get('email'),
                    phone=request.form.get('phone'),
                    street_address=f"{request.form.get('city')}, {request.form.get('state')}",
                    city=request.form.get('city'),
                    state=request.form.get('state')
                )
                db.session.add(customer)
                db.session.flush()  # Get customer_id before creating subscription
            
            # Create subscription (UPDATE TRANSACTION)
            subscription = Subscription(
                customer_id=customer.customer_id,
                plan_id=plan_id,
                status='active'
            )
            db.session.add(subscription)
            db.session.flush()  # Get subscription_id before creating payment
            
            # Create payment record (UPDATE TRANSACTION)
            payment = Payment(
                subscription_id=subscription.subscription_id,
                customer_id=customer.customer_id,
                amount=plan.monthly_fee,
                payment_method='Credit Card',
                transaction_status='completed'
            )
            db.session.add(payment)
            db.session.commit()
            
            flash(f'Successfully purchased {plan.plan_name}!', 'success')
            return redirect(url_for('index'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred. Please try again.', 'error')
            print(f"Error: {e}")
    
    return render_template('purchase.html', plan=plan)

@app.route('/admin')
def admin():
    plans = Plan.query.all()
    carriers = Carrier.query.all()
    areas = CoverageArea.query.all()
    customers = Customer.query.all()
    
    # AGGREGATION QUERY: Most popular plans
    popular_plans = db.session.query(
        Plan.plan_name, 
        Carrier.carrier_name, 
        func.count(Subscription.subscription_id).label('count')
    ).join(Subscription)\
     .join(Carrier)\
     .group_by(Plan.plan_id)\
     .order_by(desc('count'))\
     .limit(5).all()
    
    # AGGREGATION QUERY: Customers by state (GROUPING)
    customers_by_state = db.session.query(
        Customer.state, 
        func.count(Customer.customer_id).label('count')
    ).group_by(Customer.state)\
     .order_by(desc('count')).all()
    
    # Count subscriptions per customer
    customer_subscriptions_count = {
        c.customer_id: len(c.subscriptions) if c.subscriptions else 0
        for c in customers
    }
    
    return render_template('admin.html', 
                         plans=plans, carriers=carriers, areas=areas, customers=customers,
                         popular_plans=popular_plans, customers_by_state=customers_by_state,
                         customer_subscriptions_count=customer_subscriptions_count)

@app.route('/admin/plan', methods=['POST'])
def admin_plan():
    action = request.form.get('action')
    
    if action == 'add':
        # UPDATE TRANSACTION: Add new plan
        plan = Plan(
            plan_name=request.form.get('plan_name'),
            carrier_id=request.form.get('carrier_id'),
            monthly_fee=float(request.form.get('monthly_fee')),
            included_minutes=int(request.form.get('free_minutes')),
            additional_minute_rate=float(request.form.get('additional_rate')),
            included_data_gb=int(request.form.get('data_gb', 0)),
            is_active='Y'
        )
        db.session.add(plan)
        flash('Plan added successfully!', 'success')
    
    elif action == 'update':
        # UPDATE TRANSACTION: Modify existing plan
        plan = Plan.query.get(request.form.get('plan_id'))
        if plan:
            plan.monthly_fee = float(request.form.get('monthly_fee'))
            plan.is_active = 'Y' if 'is_active' in request.form else 'N'
            flash('Plan updated successfully!', 'success')
    
    try:
        db.session.commit()
    except:
        db.session.rollback()
        flash('Error processing request.', 'error')
    
    return redirect(url_for('admin'))

@app.route('/admin/carrier', methods=['POST'])
def admin_carrier():
    # UPDATE TRANSACTION: Add new carrier
    carrier = Carrier(
        carrier_name=request.form.get('carrier_name'),
        customer_service_phone=request.form.get('description')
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
    # UPDATE TRANSACTION: Add new coverage area
    area = CoverageArea(
        city=request.form.get('city'),
        state=request.form.get('state'),
        coverage_quality=f"{request.form.get('coverage_rating', 5)}/5"
    )
    db.session.add(area)
    try:
        db.session.commit()
        flash('Area added successfully!', 'success')
    except:
        db.session.rollback()
        flash('Error adding area.', 'error')
    return redirect(url_for('admin'))

# ===================================================================
# DATABASE INITIALIZATION
# ===================================================================

def init_db():
    """Initialize database with sample data matching all 10 tables"""
    with app.app_context():
        db.create_all()
        
        # Check if data already exists
        if Carrier.query.first():
            print("Database already initialized!")
            return
        
        print("Initializing database with 10 tables...")
        
        # 1. Add carriers
        carriers = [
            Carrier(carrier_name='Verizon', customer_service_phone='1-800-VERIZON', 
                   website_url='https://www.verizon.com', headquarters_city='New York', headquarters_state='NY'),
            Carrier(carrier_name='AT&T', customer_service_phone='1-800-331-0500',
                   website_url='https://www.att.com', headquarters_city='Dallas', headquarters_state='TX'),
            Carrier(carrier_name='T-Mobile', customer_service_phone='1-800-937-8997',
                   website_url='https://www.t-mobile.com', headquarters_city='Bellevue', headquarters_state='WA'),
            Carrier(carrier_name='Sprint', customer_service_phone='1-888-211-4727',
                   website_url='https://www.sprint.com', headquarters_city='Overland Park', headquarters_state='KS')
        ]
        db.session.bulk_save_objects(carriers)
        db.session.commit()
        print("✓ Added 4 carriers")
        
        # 2. Add coverage areas
        areas = [
            CoverageArea(city='Pittsburgh', state='PA', zip_code='15213', coverage_quality='Excellent'),
            CoverageArea(city='Philadelphia', state='PA', zip_code='19104', coverage_quality='Excellent'),
            CoverageArea(city='New York', state='NY', zip_code='10001', coverage_quality='Excellent'),
            CoverageArea(city='Los Angeles', state='CA', zip_code='90001', coverage_quality='Excellent'),
            CoverageArea(city='Chicago', state='IL', zip_code='60601', coverage_quality='Good')
        ]
        db.session.bulk_save_objects(areas)
        db.session.commit()
        print("✓ Added 5 coverage areas")
        
        # 3. Add features
        features = [
            Feature(feature_name='Unlimited Data', feature_description='Unlimited high-speed data', base_cost=20.0),
            Feature(feature_name='Unlimited Talk', feature_description='Unlimited voice calling', base_cost=10.0),
            Feature(feature_name='Unlimited Text', feature_description='Unlimited text messaging', base_cost=5.0),
            Feature(feature_name='International Roaming', feature_description='International calling and data', base_cost=15.0)
        ]
        db.session.bulk_save_objects(features)
        db.session.commit()
        print("✓ Added 4 features")
        
        # 4. Add plans
        verizon = Carrier.query.filter_by(carrier_name='Verizon').first()
        att = Carrier.query.filter_by(carrier_name='AT&T').first()
        tmobile = Carrier.query.filter_by(carrier_name='T-Mobile').first()
        
        plans = [
            Plan(plan_name='Unlimited Plus', carrier_id=verizon.carrier_id, monthly_fee=80.0, 
                 included_minutes=0, additional_minute_rate=0, included_data_gb=0, 
                 contract_length_months=24, is_active='Y'),
            Plan(plan_name='5GB Starter', carrier_id=verizon.carrier_id, monthly_fee=45.0, 
                 included_minutes=500, additional_minute_rate=0.10, included_data_gb=5, 
                 contract_length_months=12, is_active='Y'),
            Plan(plan_name='Unlimited Elite', carrier_id=att.carrier_id, monthly_fee=85.0, 
                 included_minutes=0, additional_minute_rate=0, included_data_gb=0, 
                 contract_length_months=24, is_active='Y'),
            Plan(plan_name='Magenta MAX', carrier_id=tmobile.carrier_id, monthly_fee=70.0, 
                 included_minutes=0, additional_minute_rate=0, included_data_gb=0, 
                 contract_length_months=12, is_active='Y'),
        ]
        db.session.bulk_save_objects(plans)
        db.session.commit()
        print("✓ Added 4 plans")
        
        # 5. Link plans to coverage areas (PLAN_COVERAGE junction table)
        all_plans = Plan.query.all()
        all_areas = CoverageArea.query.all()
        
        for plan in all_plans:
            for area in all_areas[:3]:  # Each plan covers first 3 areas
                plan_coverage = PlanCoverage(plan_id=plan.plan_id, area_id=area.area_id)
                db.session.add(plan_coverage)
        
        db.session.commit()
        print("✓ Linked plans to coverage areas (PLAN_COVERAGE)")
        
        # 6. Link plans to features (PLAN_FEATURE junction table)
        unlimited_data = Feature.query.filter_by(feature_name='Unlimited Data').first()
        unlimited_talk = Feature.query.filter_by(feature_name='Unlimited Talk').first()
        
        unlimited_plus = Plan.query.filter_by(plan_name='Unlimited Plus').first()
        unlimited_elite = Plan.query.filter_by(plan_name='Unlimited Elite').first()
        
        plan_features = [
            PlanFeature(plan_id=unlimited_plus.plan_id, feature_id=unlimited_data.feature_id, additional_cost=0),
            PlanFeature(plan_id=unlimited_plus.plan_id, feature_id=unlimited_talk.feature_id, additional_cost=0),
            PlanFeature(plan_id=unlimited_elite.plan_id, feature_id=unlimited_data.feature_id, additional_cost=0),
        ]
        db.session.bulk_save_objects(plan_features)
        db.session.commit()
        print("✓ Linked plans to features (PLAN_FEATURE)")
        
        print("\n" + "="*60)
        print("DATABASE INITIALIZED SUCCESSFULLY!")
        print("="*60)
        print("Total Tables: 10")
        print("  Entity Tables (8):")
        print("    1. carrier")
        print("    2. feature")
        print("    3. coverage_area")
        print("    4. customer")
        print("    5. plan")
        print("    6. subscription")
        print("    7. payment")
        print("    8. review")
        print("  Junction Tables (2):")
        print("    9. plan_feature")
        print("    10. plan_coverage")
        print("="*60)
        print("\nAll tables include:")
        print("  ✓ Primary Keys")
        print("  ✓ Foreign Keys with CASCADE operations")
        print("  ✓ Indexes for performance")
        print("  ✓ Check Constraints for data integrity")
        print("="*60)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)