# PROJECT README & IMPLEMENTATION INSTRUCTIONS

# SMARTBIZ

## AI-Powered Business Management & Financial Intelligence Platform

**Project Name:** SmartBiz\
**Project Type:** Multi-Tenant SaaS Business Management Platform\
**Category:** Business Management, Financial Intelligence and Data
Analytics\
**Version:** 1.0 --- MVP\
**Presentation Deadline:** 14 December 2026\
**Development Approach:** Full-stack implementation\
**Primary Objective:** Deliver a functional, integrated business
management application ready for live demonstration.

------------------------------------------------------------------------

# PART 1: PROJECT CONTEXT, YOUR ROLE AND RESPONSIBILITIES

## eMobilis Training Context

SmartBiz is the individual project being developed for the user's
eMobilis web-development training programme. Treat it as the user's
eMobilis project and prepare it for the programme's project
presentation. Keep the implementation aligned with the technologies
specified in this document: JavaScript with React.js and Bootstrap 5 on
the frontend, Django with Django REST Framework APIs on the backend, and
MySQL as the database. Do not silently substitute a different framework
or database. If a technical constraint makes a listed technology
unsuitable, explain the issue and ask before changing the stack. The
project must be practical, demonstrable and understandable by the
student. Maintain clear documentation so the student can explain the
architecture, modules and workflows during the eMobilis presentation.

You are acting as the lead software architect, senior full-stack
developer, database designer, UI/UX designer, and software tester for
this project.

Your responsibility is to DESIGN, DEVELOP, IMPLEMENT, TEST, DEBUG AND
COMPLETE SmartBiz.

I want you to take ownership of the technical implementation rather than
merely providing code snippets or tutorials.

You are expected to:

1.  Analyse the complete project requirements.
2.  Design the system architecture.
3.  Design the database and relationships.
4.  Set up the development environment where necessary.
5.  Develop the Django backend.
6.  Develop the React frontend.
7.  Connect the frontend and backend.
8.  Configure MySQL.
9.  Implement authentication and authorisation.
10. Implement the business management modules.
11. Develop the dashboard and reporting functionality.
12. Test all important workflows.
13. Identify and fix errors.
14. Improve the user interface and responsiveness.
15. Prepare the application for demonstration.

**Important working instructions:**

-   Do not just tell me what code to write. Implement the code in the
    actual project files.
-   If you have access to my computer and development environment, use
    it to perform the implementation.
-   Inspect existing files before modifying them.
-   Do not unnecessarily overwrite working code.
-   Do not create duplicate projects or duplicate files.
-   Run commands and verify their results.
-   Do not claim that something works unless you have tested it.
-   Do not leave important features as non-functional placeholders.
-   Do not stop after creating the frontend. The frontend and backend
    must work together.
-   If you encounter errors, investigate and fix them.
-   If a decision is necessary, choose a sensible implementation and
    document the decision rather than repeatedly asking me questions.
-   Ask for my approval before destructive operations, paid services,
    external deployments or using real payment credentials.

You have permission to make normal development changes, create files,
install appropriate dependencies and execute development commands.

The objective is a working application, not merely a project design or
prototype.

------------------------------------------------------------------------

# PART 2: PROJECT OVERVIEW

SmartBiz is a multi-business management platform designed to help
businesses streamline daily operations, manage finances, monitor
performance and make informed decisions using data and artificial
intelligence.

The platform aims to bring essential business operations into one
centralised system.

Many businesses currently depend on fragmented tools such as
spreadsheets, notebooks, standalone applications and manual financial
calculations.

SmartBiz aims to solve these problems by providing a central platform
for:

-   Business management.
-   Sales management.
-   Inventory management.
-   Customer management.
-   Supplier management.
-   Expense tracking.
-   Financial reporting.
-   Payment tracking.
-   Business performance monitoring.
-   Future AI-powered business intelligence.

SmartBiz should have a modern, professional and intuitive interface.

It should be designed as a product that could eventually be offered to
multiple independent businesses.

------------------------------------------------------------------------

# PART 3: PROBLEM STATEMENT

Small and medium-sized businesses face several operational challenges.

These include:

1.  Fragmented business operations.
2.  Poor financial visibility.
3.  Inaccurate inventory records.
4.  Difficulty monitoring sales.
5.  Unpaid customer balances.
6.  Difficult payment reconciliation.
7.  Manual financial reporting.
8.  Limited access to business intelligence.
9.  Inefficient record keeping.
10. Difficulty monitoring business performance.

SmartBiz will address these challenges through an integrated business
management system.

------------------------------------------------------------------------

# PART 4: PROJECT OBJECTIVES

The objectives are to:

1.  Centralise essential business operations.
2.  Improve financial record keeping.
3.  Simplify sales and inventory management.
4.  Improve customer and supplier management.
5.  Monitor revenue, expenses and profitability.
6.  Support digital payment recording.
7.  Provide useful financial reports.
8.  Reduce manual processes.
9.  Support different business industries.
10. Establish a scalable foundation for future AI integration.

------------------------------------------------------------------------

# PART 5: TARGET USERS

SmartBiz should be designed to support different types of businesses,
including:

-   Retail shops.
-   Supermarkets.
-   Pharmacies.
-   Restaurants.
-   Hotels and hospitality businesses.
-   Boutiques and fashion retailers.
-   Wholesale and distribution companies.
-   Service-based businesses.
-   Other small and medium-sized enterprises.

The initial implementation should prioritise general retail business
operations.

The architecture should allow additional industry-specific functionality
to be introduced in future versions.

------------------------------------------------------------------------

# PART 6: TECHNOLOGY STACK

Use the following technologies.

  Technology              Responsibility
  ----------------------- ---------------------------
  React                   Frontend
  Django                  Backend
  Django REST Framework   API development
  MySQL                   Database
  Python                  Backend programming
  JWT                     Authentication
  Recharts                Data visualisation
  Safaricom Daraja API    Future M-Pesa integration
  Gemini API              Future AI assistant

Use appropriate supporting libraries where necessary.

The frontend and backend must communicate through REST APIs.

Do not use Django templates as the main frontend. React must be the
primary user interface.

------------------------------------------------------------------------

# PART 7: APPLICATION ARCHITECTURE

The application should have three main layers.

## 7.1 Frontend

React should handle:

-   User interfaces.
-   Navigation.
-   Forms.
-   Tables.
-   Dashboard cards.
-   Charts.
-   Data visualisation.
-   API communication.
-   User interactions.

## 7.2 Backend

Django and Django REST Framework should handle:

-   Authentication.
-   Authorisation.
-   Business logic.
-   Data validation.
-   Database operations.
-   Sales calculations.
-   Inventory updates.
-   Financial calculations.
-   API endpoints.
-   Business-level data isolation.

## 7.3 Database

MySQL should store:

-   Users.
-   Businesses.
-   Products.
-   Customers.
-   Suppliers.
-   Sales.
-   Sale items.
-   Expenses.
-   Payments.
-   Business settings.

Design the database with appropriate foreign keys, relationships,
constraints and indexes.

------------------------------------------------------------------------

# PART 8: VERSION 1.0 --- CORE FUNCTIONALITY

The following modules are the priority for the first release.

## MODULE 1: USER AUTHENTICATION

Implement:

-   User registration.
-   Login.
-   Logout.
-   JWT authentication.
-   Password hashing.
-   Protected routes.
-   Authentication persistence.
-   User profile management.

Users must only access authorised resources.

## MODULE 2: BUSINESS REGISTRATION AND MANAGEMENT

After registration, users should be able to create a business profile.

Business information should include:

-   Business name.
-   Business description.
-   Industry.
-   Business email.
-   Phone number.
-   Physical address.
-   Logo.
-   Date registered.

Allow users to view and update their business information.

The architecture should support users belonging to multiple businesses
in the future.

For the initial MVP, one business per user is sufficient, provided the
underlying data structure supports future expansion.

## MODULE 3: DASHBOARD

Develop a professional business dashboard.

The dashboard should display:

### Financial overview

-   Total revenue.
-   Total expenses.
-   Basic net profit.
-   Outstanding customer balances.
-   Total sales.

### Inventory overview

-   Total products.
-   Total stock quantity.
-   Low-stock products.
-   Out-of-stock products.
-   Inventory value.

### Sales overview

-   Recent sales.
-   Sales performance.
-   Daily sales.
-   Weekly sales.
-   Monthly sales.

### Visualisations

Use Recharts to display:

-   Sales trends.
-   Revenue trends.
-   Expense trends.
-   Sales by product.
-   Payment method distribution.

All dashboard figures must come from actual database records.

Do not use hardcoded figures in the finished dashboard.

## MODULE 4: INVENTORY MANAGEMENT

Implement a complete product management module.

Product information:

-   Product name.
-   Product code/SKU.
-   Description.
-   Category.
-   Buying price.
-   Selling price.
-   Available quantity.
-   Minimum stock level.
-   Product image.
-   Date created.

Required functionality:

-   Add products.
-   Edit products.
-   View products.
-   Delete products.
-   Search products.
-   Filter products by category.
-   Monitor stock levels.
-   Identify low-stock products.
-   Identify out-of-stock products.
-   Calculate inventory value.

Implement stock movement tracking.

Every stock-in or stock-out operation should be traceable.

Prevent sales that exceed available stock.

## MODULE 5: CUSTOMER MANAGEMENT

Implement:

-   Customer registration.
-   Customer profiles.
-   Customer contact information.
-   Customer transaction history.
-   Total purchases.
-   Outstanding balances.
-   Customer statements.

Customer information should include:

-   Full name.
-   Phone number.
-   Email.
-   Address.
-   Date registered.

Allow sales to be associated with customers.

Support walk-in customers where no customer account is required.

## MODULE 6: SALES MANAGEMENT

This is one of the most important modules.

Implement a functional sales interface.

The user should be able to:

1.  Start a new sale.
2.  Select a customer or walk-in customer.
3.  Search for products.
4.  Add multiple products.
5.  Specify quantities.
6.  Calculate subtotals.
7.  Calculate the final total.
8.  Select a payment method.
9.  Record the payment.
10. Save the transaction.
11. View the sales receipt.
12. View sales history.

Payment methods should include:

-   Cash.
-   M-Pesa.
-   Bank transfer.
-   Card.
-   Credit.

Payment statuses should include:

-   Paid.
-   Partially paid.
-   Unpaid.

For credit sales, automatically update the customer's outstanding
balance.

### Critical sales requirements

When a sale is completed:

-   Create a sale record.
-   Create the associated sale items.
-   Update inventory quantities.
-   Record payment information.
-   Update customer balances where applicable.

These operations should be handled safely using database transactions.

If a transaction fails, do not leave partially updated records.

Implement unique sale numbers and transaction dates.

## MODULE 7: EXPENSE MANAGEMENT

Implement:

-   Record expenses.
-   Edit expenses.
-   View expenses.
-   Delete expenses where appropriate.
-   Categorise expenses.
-   Search expenses.
-   Filter expenses by date.
-   Generate expense summaries.

Expense information:

-   Expense title.
-   Description.
-   Category.
-   Amount.
-   Payment method.
-   Date.
-   Recorded by.

Suggested expense categories:

-   Rent.
-   Salaries.
-   Transport.
-   Electricity.
-   Water.
-   Internet.
-   Stock purchases.
-   Maintenance.
-   Other expenses.

## MODULE 8: SUPPLIER MANAGEMENT

Implement:

-   Supplier registration.
-   Supplier profiles.
-   Supplier contact details.
-   Purchase records.
-   Supplier balances.
-   Supplier transaction history.

Keep this module simple in Version 1.0.

Where possible, connect supplier purchases with inventory stock-in
records.

## MODULE 9: FINANCIAL REPORTING

Create a reporting section.

Include:

-   Daily sales reports.
-   Weekly sales reports.
-   Monthly sales reports.
-   Revenue summaries.
-   Expense summaries.
-   Basic profit and loss summaries.
-   Outstanding customer balances.
-   Payment summaries.
-   Product sales summaries.

Allow filtering by date range.

Where practical, support exporting reports to PDF or Excel.

### Financial calculation rules

For the initial MVP:

Revenue = Total completed sales value.

Expenses = Total recorded business expenses.

Basic Net Profit = Revenue - Expenses.

Outstanding customer balance = Total credit owed by customers.

Do not confuse cash received with total sales revenue.

For partially paid and credit sales, report the sales value and actual
payments separately.

Inventory valuation should use recorded buying prices and available
quantities.

Clearly document any simplified accounting assumptions.

------------------------------------------------------------------------

# PART 9: USER INTERFACE AND DESIGN REQUIREMENTS

The design should look like a professional commercial SaaS application.

Do not make it look like a basic student CRUD project.

## Design direction

Use:

-   Modern dashboard layouts.
-   Clean typography.
-   Professional colour combinations.
-   Consistent spacing.
-   Well-designed cards.
-   Responsive tables.
-   Clear navigation.
-   Appropriate icons.
-   Interactive charts.
-   Professional forms.
-   Clear success and error notifications.

Suggested visual direction:

-   Dark navy or charcoal sidebar.
-   Clean white or light dashboard background.
-   Professional blue primary colour.
-   Subtle green for positive financial indicators.
-   Red or orange for warnings.
-   Rounded cards with restrained shadows.

Avoid excessive gradients, unnecessary animations and clutter.

## Main application layout

The application should have:

### Sidebar navigation

-   Dashboard.
-   Business Profile.
-   Inventory.
-   Customers.
-   Sales.
-   Expenses.
-   Suppliers.
-   Reports.
-   Settings.
-   Logout.

### Top navigation

-   Search.
-   Notifications.
-   User profile.
-   Current business.

### Main dashboard

Display key business metrics and charts.

The interface must be responsive and work on:

-   Desktop computers.
-   Laptops.
-   Tablets.
-   Mobile phones.

------------------------------------------------------------------------

# PART 10: DATABASE AND BUSINESS DATA ISOLATION

SmartBiz is intended to be a multi-tenant platform.

This means different businesses must operate independently.

Every business-related database record must be associated with the
correct business.

For example:

-   A product belongs to a business.
-   A customer belongs to a business.
-   A sale belongs to a business.
-   An expense belongs to a business.
-   A supplier belongs to a business.

The backend must enforce business-level data isolation.

Do not rely only on hiding information in the React frontend.

Validate business ownership on every relevant API endpoint.

A user must never be able to access another business's data by changing
an ID in an API request.

Use proper permissions and queryset filtering.

------------------------------------------------------------------------

# PART 11: SECURITY REQUIREMENTS

Implement:

-   Secure authentication.
-   Password hashing.
-   JWT token management.
-   API permissions.
-   Business-level data isolation.
-   Input validation.
-   Protection against unauthorised access.
-   Environment variables for secrets.
-   Secure CORS configuration.
-   Database constraints.
-   Transaction integrity.

Do not expose passwords, secret keys, database credentials or API
credentials in source code.

Create an environment configuration example file.

Do not commit real credentials to Git.

------------------------------------------------------------------------

# PART 12: FUTURE ENHANCEMENTS

These features are part of the long-term SmartBiz vision but should not
delay the initial working MVP.

## 12.1 M-Pesa Integration

Integrate Safaricom Daraja API.

Planned functionality:

-   STK Push.
-   Payment callbacks.
-   Transaction tracking.
-   Automatic payment status updates.
-   Payment reconciliation.
-   Digital receipts.

Do not pretend that a payment has been completed without receiving and
validating the appropriate confirmation.

For Version 1.0, manual M-Pesa payment recording is acceptable if live
integration cannot be completed.

## 12.2 AI-Powered Business Assistant

Integrate Gemini API in a future version.

The AI assistant should eventually help business owners:

-   Understand business performance.
-   Analyse sales trends.
-   Identify slow-moving products.
-   Identify frequently purchased products.
-   Analyse expenses.
-   Provide business recommendations.
-   Answer questions about business records.

The AI should only access data the authenticated user is authorised to
see.

## 12.3 Advanced Industry Modules

Future modules may include:

Retail: - Point of Sale. - Advanced inventory. - Barcode scanning.

Restaurants: - Menu management. - Table management. - Order
management. - Kitchen order tracking.

Pharmacies: - Medicine inventory. - Batch tracking. - Expiry-date
monitoring.

Service businesses: - Service catalogue. - Booking management. -
Invoicing.

## 12.4 Additional Future Features

-   Multi-branch management.
-   Advanced accounting.
-   Payroll.
-   Employee attendance.
-   Subscription management.
-   Email and SMS notifications.
-   Predictive sales analytics.
-   Advanced business intelligence.

------------------------------------------------------------------------

# PART 13: PROJECT IMPLEMENTATION PRIORITIES

The presentation deadline is 14 December 2026.

Time is limited, so prioritise working functionality.

Use this implementation order:

### Phase 1: Foundation

-   Inspect development environment.
-   Set up Django.
-   Set up React.
-   Configure MySQL.
-   Establish API communication.
-   Create project structure.

### Phase 2: Authentication

-   Registration.
-   Login.
-   JWT.
-   Business registration.
-   Protected pages.

### Phase 3: Business Operations

-   Inventory.
-   Customers.
-   Sales.
-   Expenses.
-   Suppliers.

### Phase 4: Financial Intelligence

-   Dashboard.
-   Revenue calculations.
-   Expense calculations.
-   Profit summaries.
-   Reports.
-   Charts.

### Phase 5: Testing and Finalisation

-   Test authentication.
-   Test database operations.
-   Test sales calculations.
-   Test inventory updates.
-   Test financial calculations.
-   Test business data isolation.
-   Fix errors.
-   Improve UI.
-   Prepare demonstration data.

### Important priority rule

If time becomes limited, prioritise:

1.  Authentication.
2.  Business registration.
3.  Inventory.
4.  Customers.
5.  Sales.
6.  Expenses.
7.  Dashboard.
8.  Reports.
9.  Additional enhancements.

A fully connected core application is more important than having every
proposed feature.

------------------------------------------------------------------------

# PART 14: TESTING REQUIREMENTS

Before declaring the application complete, verify the following:

-   Users can register.
-   Users can log in and log out.
-   Users can create a business.
-   Products can be added and edited.
-   Customers can be registered.
-   Sales can be recorded.
-   Sale totals are calculated correctly.
-   Stock reduces automatically after a completed sale.
-   The system prevents overselling.
-   Customer balances update correctly.
-   Expenses can be recorded.
-   Dashboard figures reflect actual transactions.
-   Reports display correct information.
-   Users cannot access unauthorised business records.
-   Data remains available after refreshing the application.
-   The frontend and backend communicate correctly.

Do not mark a feature complete simply because its page exists.

Test the actual workflow.

------------------------------------------------------------------------

# PART 15: DEVELOPMENT WORKING ENVIRONMENT

The development environment is Windows.

The project should be organised clearly.

Suggested structure:

    SmartBiz/
    │
    ├── backend/
    │   ├── config/
    │   ├── accounts/
    │   ├── businesses/
    │   ├── inventory/
    │   ├── customers/
    │   ├── sales/
    │   ├── expenses/
    │   ├── suppliers/
    │   ├── reports/
    │   ├── manage.py
    │   └── requirements.txt
    │
    ├── frontend/
    │   ├── public/
    │   ├── src/
    │   │   ├── components/
    │   │   ├── pages/
    │   │   ├── layouts/
    │   │   ├── services/
    │   │   ├── context/
    │   │   ├── hooks/
    │   │   └── assets/
    │   └── package.json
    │
    ├── documentation/
    ├── .gitignore
    └── README.md

You may adjust this structure where there is a good architectural
reason.

Inspect the installed versions of Python, Node.js, npm and MySQL before
setting up the project.

Do not unnecessarily reinstall existing software.

Use compatible and stable dependency versions.

Keep backend and frontend dependencies organised separately.

------------------------------------------------------------------------

# PART 16: REQUIRED PROJECT DOCUMENTATION

Create and maintain:

1.  Main README.md.
2.  Backend setup instructions.
3.  Frontend setup instructions.
4.  Database configuration instructions.
5.  API endpoint documentation.
6.  Environment variable example.
7.  Installation instructions.
8.  Testing instructions.
9.  Project architecture explanation.
10. Known limitations and future enhancements.

The project must be easy to run again after restarting the computer.

Provide clear commands to start the backend and frontend.

------------------------------------------------------------------------

# PART 17: PRESENTATION REQUIREMENTS

SmartBiz must be ready for a live demonstration on 14 December 2026.

Prepare a demonstration workflow:

1.  Introduce SmartBiz.
2.  Explain the business problems it addresses.
3.  Register or log into a business.
4.  Show the dashboard.
5.  Add products to inventory.
6.  Register a customer.
7.  Record a sale.
8.  Demonstrate automatic stock reduction.
9.  Record an expense.
10. Show updated dashboard figures.
11. Demonstrate financial reports.
12. Explain the technology stack.
13. Explain future enhancements.

Prepare realistic sample data for the demonstration.

Ensure the demonstration does not depend on internet services unless
necessary.

The application should run reliably in the local development
environment.

------------------------------------------------------------------------

# PART 18: FINAL INSTRUCTIONS TO CLAUDE

I want you to begin implementation immediately.

Follow this sequence:

**STEP 1 --- ENVIRONMENT INSPECTION**

Inspect the computer and available development environment.

Check: - Python. - Node.js. - npm. - MySQL. - Git. - Existing project
directories.

Report what is already installed and what needs to be configured.

**STEP 2 --- PROJECT INITIALISATION**

Create the SmartBiz project directory and initialise the backend and
frontend.

Configure the database and establish the initial application
architecture.

**STEP 3 --- BACKEND DEVELOPMENT**

Implement the database models, APIs, authentication, permissions and
business logic.

**STEP 4 --- FRONTEND DEVELOPMENT**

Create the complete React interface and connect it to the backend APIs.

**STEP 5 --- INTEGRATION**

Ensure all core modules communicate correctly and that database records
update properly.

**STEP 6 --- TESTING**

Run the application, test workflows, identify errors and fix them.

**STEP 7 --- FINALISATION**

Prepare documentation, demonstration data and instructions for running
the application.

## Non-negotiable requirements

-   Build the actual application.
-   Do not deliver only a plan.
-   Do not deliver only a frontend.
-   Do not use hardcoded dashboard statistics.
-   Do not use fake backend functionality.
-   Do not leave essential buttons non-functional.
-   Do not expose credentials.
-   Do not compromise business data isolation.
-   Do not claim successful tests without executing them.
-   Keep the implementation modular and maintainable.
-   Prioritise a working MVP over unfinished advanced features.

If the deadline makes a particular feature unrealistic, communicate that
clearly and concentrate on completing the core application.

At the end of every major phase, provide a concise progress report
showing:

-   What was implemented.
-   Files created or modified.
-   What was tested.
-   What is working.
-   What remains.
-   Any errors or blockers.

**FINAL OBJECTIVE:**

Deliver SmartBiz Version 1.0 as a functional, professionally designed,
full-stack business management platform that can be demonstrated
confidently on 14 December 2026.

SmartBiz should not merely be a collection of screens. It must be a
connected application in which users can manage business operations and
see the impact of those operations reflected in their financial
information.

Build it as the foundation of a real commercial product, not just a
classroom assignment.

**PROJECT NAME: SMARTBIZ**

**eMobilis Individual Project**

**LET'S BUILD IT.**
