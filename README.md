# FoodWise

## Smart Food Waste Monitoring and Demand Forecasting System

FoodWise is a web-based restaurant management system developed
as a final-year Computer Science project.

The system aims to help restaurants monitor food waste, manage
inventory, record daily sales and predict future food demand
using machine learning.

FoodWise combines database management, web development,
data analytics and machine learning into a single application.

## Project Objectives

- Monitor and manage restaurant inventory.
- Record food waste and identify common causes.
- Track daily food sales and revenue.
- Predict food demand using historical sales data.
- Provide visual analytics to support decision-making.
- Support multiple restaurants with role-based access.
- Encourage better food preparation and waste reduction.

## Main Features

### Inventory Management

- Add, view, edit and delete ingredients.
- Monitor stock quantities.
- Track ingredient expiry dates.
- Identify expired and soon-to-expire ingredients.

### Food Waste Management

- Record food waste quantities.
- Categorise reasons for food waste.
- Edit and delete waste records.
- Analyse food waste patterns.

### Sales Management

- Record daily food sales.
- Manage quantities sold and unit prices.
- Calculate sales revenue.
- View historical sales records.

### Demand Forecasting

- Predict food demand using Linear Regression.
- Analyse historical restaurant sales.
- Generate food preparation recommendations.
- Display machine learning evaluation metrics.

### Analytics and Reporting

- Monthly sales trends.
- Food sales comparison.
- Monthly revenue trends.
- Food waste reason analysis.
- Inventory expiry status.

### Authentication and User Management

- Secure password hashing.
- Administrator and restaurant manager roles.
- Restaurant-specific access permissions.
- Administrator-controlled manager registration.
- Login and logout functionality.

### Progressive Web Application

- Responsive website design.
- Desktop application installation.
- Web application manifest.
- Service worker registration.
- Static resource caching.

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python 3.12 | Programming language |
| Flask | Backend web framework |
| MySQL | Relational database |
| HTML5 | Website structure |
| CSS3 | Website styling |
| JavaScript | Frontend functionality |
| Chart.js | Interactive charts |
| Pandas | Data processing |
| NumPy | Numerical calculations |
| Scikit-learn | Machine learning |
| Matplotlib | Data visualisation |
| Joblib | Model storage |
| Werkzeug | Password hashing |
| Git and GitHub | Version control |
| Visual Studio Code | Development environment |

## System Architecture

The application follows a three-layer architecture:

1. Presentation Layer:
   HTML, CSS and JavaScript.

2. Application Layer:
   Python and Flask.

3. Database Layer:
   MySQL.

The machine learning component uses historical sales data
to generate demand predictions.

## Project Structure

```text
FoodWise/
├── database/
│   └── schema.sql
├── data/
│   └── simulated/
├── models/
│   └── demand_forecast.joblib
├── static/
│   ├── css/
│   ├── icons/
│   ├── js/
│   ├── manifest.json
│   └── service-worker.js
├── templates/
├── app.py
├── create_admin.py
├── inspect_dataset.py
├── prepare_dataset.py
├── verify_dataset.py
├── import_sales.py
├── forecast_model.py
├── test_forecast.py
├── test_db.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Install the following software:

- Python 3.12
- MySQL Server
- Git
- A modern web browser

### Step 1: Clone the Repository

Clone this GitHub repository and open the FoodWise
project directory in a terminal.

### Step 2: Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure the MySQL Database

Ensure that MySQL Server is running.

Import the database schema into a fresh MySQL installation:

```bash
mysql -u root -p < database/schema.sql
```

Open MySQL:

```bash
mysql -u root -p
```

Create a dedicated database user:

```sql
CREATE USER 'foodwise_user'@'localhost'
IDENTIFIED BY 'REPLACE_WITH_YOUR_OWN_PASSWORD';

GRANT ALL PRIVILEGES ON foodwise.*
TO 'foodwise_user'@'localhost';

FLUSH PRIVILEGES;
```

Replace the example password with your own secure password.

The database schema contains the required table definitions.

Import the fictional demonstration records into the newly
created empty database:

```bash
mysql -u root -p < database/seed.sql
```

The seed file contains sample restaurants, inventory,
food waste and sales records. It does not contain
user accounts or passwords.
Do not import the schema into an existing FoodWise database
without creating a backup first.

### Step 5: Create an Administrator Account

```bash
python create_admin.py
```

Follow the instructions displayed in the terminal.

### Step 6: Run the Application

```bash
python app.py
```

Enter the MySQL password for the FoodWise database user
when requested.

Open the following address in a web browser:

http://127.0.0.1:5000

Log in using the administrator account created earlier.

## Database Design

The FoodWise database contains five main tables:

| Table | Description |
|-------|-------------|
| restaurants | Restaurant information |
| inventory | Ingredient and stock records |
| food_waste | Food waste records |
| sales | Daily food sales |
| users | User accounts and access roles |

Primary keys, foreign keys and database constraints
are used to maintain data integrity.

## Machine Learning Model

FoodWise uses a Linear Regression model to predict
food demand based on historical restaurant sales.

### Dataset Summary

- Dataset source: Mendeley Data
- Historical sales records: 5,320
- Historical days: 760
- Food categories: 7
- Training data: 80%
- Testing data: 20%

A chronological split was used to evaluate the model
on later historical observations.

### Model Evaluation

| Evaluation Metric | Result |
|-------------------|--------|
| Mean Absolute Error (MAE) | 5.5969 |
| Root Mean Squared Error (RMSE) | 7.8914 |
| R-squared (R²) | 0.6764 |

The model explains approximately 67.64% of the variation
in the historical test data.

The trained model is stored in:

```text
models/demand_forecast.joblib
```

### Model Testing

```bash
python test_forecast.py
```

### Dataset Availability

The original historical dataset and its processed copies
are excluded from the repository pending confirmation
of redistribution permissions.

The historical dataset must be obtained separately
to reproduce the original training and sales analysis.

Historical revenue values are calculated using simulated
food prices and do not represent actual restaurant revenue.

## User Roles

### Administrator

- Access all restaurants.
- Manage restaurant information through available modules.
- Create restaurant manager accounts.
- Access inventory, food waste, sales and analytics.
- Access the historical forecasting demonstration.

### Restaurant Manager

- Access the assigned restaurant.
- Manage inventory, food waste and sales records.
- View restaurant-specific analytics.
- Access forecasting where available.

## System Testing

The application was manually tested during development
and final system testing.

Testing covered:

- Database connectivity.
- Inventory management.
- Food waste management.
- Sales management.
- Demand forecasting.
- Analytics and reporting.
- Authentication and user permissions.
- Responsive website design.
- Progressive Web Application functionality.

## Current Limitations

- The application requires a running Flask server
  and MySQL database.
- Demand forecasting uses historical demonstration data.
- The model does not automatically retrain on new sales.
- Historical revenue uses simulated prices.
- Inventory is not automatically deducted from sales
  or food waste records.
- Full offline functionality is not supported.
- Advanced production-level security is not implemented.
- The application is intended as an academic prototype.

## Future Development

Possible future improvements include:

- Live demand forecasting.
- Automatic machine learning model retraining.
- Automated inventory updates.
- Supplier management.
- Staff management and scheduling.
- Expense and profit analysis.
- Automated expiry notifications.
- Advanced security features.
- Cloud deployment.
- Improved mobile application support.

## Project Purpose

FoodWise was developed for academic purposes to demonstrate
the practical application of software engineering,
database management, web development and machine learning
in addressing restaurant food waste.