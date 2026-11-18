# Cell Phone Plan Database & Management System

A full-stack database application for browsing, comparing, and purchasing cell phone plans, with customer account management and an administrative dashboard. Developed as an **INFSCI 1500 final project**.

## Overview

The application connects a Flask web interface to a MySQL relational database. Customers can explore plans by carrier, location, and price, review plan details, register or log in, purchase a plan, and view their own transaction history. Administrators can manage carriers and plans and review summary analytics.

The project began with a 10-table relational schema and was expanded to **11 tables** when user authentication was added after the initial demonstration.

## Tech Stack

| Layer | Technologies |
| --- | --- |
| Backend | Python, Flask, SQLAlchemy ORM |
| Database | MySQL, PyMySQL |
| Frontend | HTML, CSS, JavaScript, Jinja2 templates |
| Database tools | SQL DDL, joins, aggregations, indexes, foreign-key constraints |

## Features

### Customer Experience

- **Browse and compare plans:** Filter active plans by carrier, state, and maximum monthly price.
- **View plan details:** See monthly pricing, included minutes and data, coverage areas, and plan information.
- **Sort and discover plans:** Sort by name, price, or included data; see budget-friendly plans and the cheapest plan offered by each carrier.
- **Purchase plans:** Submit customer details and create associated customer, subscription, and payment records.
- **Account access:** Register, log in, and log out using the added user authentication system.
- **Personal transaction history:** View payment details for the logged-in customer's purchases only.

### Administration

- **Role-based access:** Administrative management routes are restricted to admin users.
- **Carrier and plan management:** Create, read, update, and delete carriers and plans.
- **Dashboard analytics:** View counts and summaries, including popular plans, customers by state, cheapest plans per carrier, and revenue by carrier.

## Database Design

The final database consists of **11 tables**:

| Table | Purpose |
| --- | --- |
| `CARRIER` | Carrier names and contact details |
| `PLAN` | Monthly fees, allowances, contract details, and carrier association |
| `FEATURE` | Optional plan features and base costs |
| `PLAN_FEATURE` | Many-to-many relationship between plans and features |
| `COVERAGE_AREA` | Geographic coverage information |
| `PLAN_COVERAGE` | Many-to-many relationship between plans and coverage areas |
| `CUSTOMER` | Customer contact and address information |
| `SUBSCRIPTION` | Customer plan subscriptions and statuses |
| `PAYMENT` | Subscription payment transactions |
| `REVIEW` | Plan ratings and review data |
| `USER` | Login credentials, roles, and optional customer association |

The schema was designed around **Third Normal Form (3NF)** and uses primary keys, foreign keys, composite keys for junction tables, and validation constraints to support referential integrity. The design also uses cascade behavior for certain related records.

### SQL and Querying

The application demonstrates relational querying through:

- `JOIN` operations across payments, subscriptions, plans, and carriers to display transaction history.
- `ORDER BY` for sorting plans by price, name, and data allowance.
- `GROUP BY` with `MIN`, `COUNT`, and `SUM` for plan pricing and administrative analytics.
- Indexes on user email, payment customer ID, and plan price for common lookups.

Example: retrieve the lowest monthly plan price by carrier.

```sql
SELECT carrier.carrier_name,
       MIN(plan.monthly_fee) AS min_price
FROM carrier
JOIN plan ON carrier.carrier_id = plan.carrier_id
WHERE plan.is_active = 'Y'
GROUP BY carrier.carrier_id;
```

## Application Structure

The report describes a Flask application with Jinja2 templates for the homepage, plan browsing, plan details, purchasing, and administration. Styling is organized into separate CSS files, with JavaScript used for interactions such as admin dashboard tabs.

Flask routes connect the pages to SQLAlchemy models, which map the application data to MySQL tables.

## Running Locally

**Prerequisites:** Python, MySQL, and the project's application source files.

1. Create a local MySQL database named `cellphone`.
2. Configure the application's SQLAlchemy connection with your own MySQL credentials. The report uses the following connection format:

   ```python
   app.config['SQLALCHEMY_DATABASE_URI'] = (
       'mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/cellphone'
   )
   ```

3. Install the dependencies required by the application, including Flask, Flask-SQLAlchemy, and PyMySQL.
4. Create the database tables using the project's schema or model initialization process, and load any required sample data.
5. Run the Flask application:

   ```bash
   python app.py
   ```

> **Note:** These steps reflect the architecture documented in the project report. Confirm the exact dependency file, database setup scripts, and run commands against the files in this repository before treating them as a complete setup guide. Do not commit real database credentials.

## Testing

The project report documents manual tests covering:

- Successful MySQL connectivity and creation of the original 10 database tables.
- Correct loading of sample carrier data and foreign-key relationships.
- Plan browsing with individual and combined filters.
- Purchase flows that create customer, subscription, and payment records.
- Admin dashboard counts, data displays, and tab switching.
- Rejection of invalid foreign keys and verification of cascade-delete behavior.
- Handling of inactive plan purchases and duplicate customer emails.

The report also documents the subsequent addition of authentication, customer-specific transaction logs, sorting and aggregation queries, and protected carrier/plan CRUD operations.

## Design Considerations

- **Data integrity:** Foreign keys and constraints help maintain consistent relationships between carriers, plans, customers, and transactions.
- **Normalization:** The relational model separates entities and many-to-many relationships to reduce redundancy.
- **Access control:** The final version distinguishes customer and administrator roles and restricts transaction history to the logged-in customer.
- **Query-driven analytics:** SQL joins and aggregations support operational reporting without requiring a separate analytics platform.

## Project Documentation

For the E-R diagrams, relational schemas, SQL DDL, UI screenshots, testing notes, and post-demonstration improvements, see the **INFSCI 1500 Final Project** report included with the project materials.

## Key Takeaways

This project provided hands-on experience designing a normalized relational database, integrating MySQL with a Flask application, implementing customer-facing workflows, and extending a system with authentication, authorization, SQL analytics, and administrative CRUD functionality.
