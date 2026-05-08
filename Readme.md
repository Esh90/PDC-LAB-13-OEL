# SolrShop — Apache Solr E-Commerce Search Application

> **CS-347 Parallel and Distributed Computing | Lab 13 — Open Ended Lab**
> 

---

## Table of Contents

- [Project Overview](#project-overview)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation and Setup](#installation-and-setup)
  - [Phase 1 — Environment Setup](#phase-1--environment-setup)
  - [Phase 2 — Generate the Dataset](#phase-2--generate-the-dataset)
  - [Phase 3 — Start Solr and Create Core](#phase-3--start-solr-and-create-core)
  - [Phase 4 — Configure the Schema](#phase-4--configure-the-schema)
  - [Phase 5 — Index the Dataset](#phase-5--index-the-dataset)
  - [Phase 6 — Run the Flask Web App](#phase-6--run-the-flask-web-app)
- [Dataset Description](#dataset-description)
- [Solr Queries Reference](#solr-queries-reference)
- [Web Application Features](#web-application-features)
- [Service URLs](#service-urls)
- [Restarting Services](#restarting-services)
- [Checklist — Lab Deliverables](#checklist--lab-deliverables)

---

## Project Overview

This project implements a full-featured **e-commerce product search system** built on **Apache Solr**. It demonstrates how a dedicated search engine can power rich search experiences that are not possible with traditional databases.

The system was built in two parts:

**Task 1 — Solr Search Engine:**
A custom dataset of **1,000 e-commerce products** was generated, indexed into Apache Solr with a carefully designed schema, and queried using ten different query types including full-text search, field-specific search, range filters, faceted navigation, sorting, highlighting, wildcard search, and relevance boosting.

**Task 2 — Web Interface:**
A **Flask web application** was developed that integrates with Solr in real time, providing a polished browser-based search interface with autocomplete, faceted filters, price range filtering, sorting, pagination, and highlighted search results.

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Search Engine | Apache Solr 8.8.2 |
| Backend | Python 3 + Flask |
| HTTP Client (Python) | Requests library |
| Frontend | HTML5 + CSS3 + Vanilla JavaScript |
| Dataset | Generated CSV (Python script) |
| Operating System | Ubuntu 24 (Linux) |

---

## Project Structure

```
cs347-solr-lab/
│
├── generate_dataset.py          # Generates 1,000 product records as CSV
├── ecommerce_products.csv       # Generated dataset (1,000 rows, 9 fields)
│
└── ecommerce_search/            # Flask web application
    ├── app.py                   # Flask backend with Solr integration
    └── templates/
        └── index.html           # Frontend (search UI, autocomplete, facets, pagination)
```

---

## Prerequisites

- Ubuntu 20.04 / 22.04 / 24 Linux
- Apache Solr installed at `/opt/solr/` (see LMS installation guide)
- Java 11 or higher (required by Solr)
- Python 3.x
- pip3

---

## Installation and Setup

Follow these phases in order from top to bottom.

---

### Phase 1 — Environment Setup

Install the required system packages and Python libraries:

```bash
sudo apt install curl -y
sudo apt install python3-pip -y
pip3 install flask requests
```

---

### Phase 2 — Generate the Dataset

Save the `generate_dataset.py` file in your home directory, then run it:

```bash
python3 ~/generate_dataset.py
```

**Expected output:**
```
Dataset generated: 1000 products saved to ~/ecommerce_products.csv
```

Verify the first few rows:

```bash
head -5 ~/ecommerce_products.csv
```

---

### Phase 3 — Start Solr and Create Core

```bash
# Start Solr server
/opt/solr/bin/solr start

# Wait and verify Solr is running
sleep 5 && curl -s "http://localhost:8983/solr/admin/cores?action=STATUS&wt=json" | python3 -m json.tool | head -20

# Create the ecommerce search core
/opt/solr/bin/solr create_core -c ecommerce
```

Confirm the core exists at: http://localhost:8983/solr/#/ecommerce

---

### Phase 4 — Configure the Schema

Run each curl command to add the required fields to the schema:

```bash
# title — text_general for full-text search
curl -X POST -H 'Content-type:application/json' \
  "http://localhost:8983/solr/ecommerce/schema" \
  -d '{"add-field": {"name":"title", "type":"text_general", "stored":true, "indexed":true}}'

# category — string for exact match and faceting
curl -X POST -H 'Content-type:application/json' \
  "http://localhost:8983/solr/ecommerce/schema" \
  -d '{"add-field": {"name":"category", "type":"string", "stored":true, "indexed":true}}'

# brand — string for exact match and faceting
curl -X POST -H 'Content-type:application/json' \
  "http://localhost:8983/solr/ecommerce/schema" \
  -d '{"add-field": {"name":"brand", "type":"string", "stored":true, "indexed":true}}'

# price — pdouble for range queries and sorting
curl -X POST -H 'Content-type:application/json' \
  "http://localhost:8983/solr/ecommerce/schema" \
  -d '{"add-field": {"name":"price", "type":"pdouble", "stored":true, "indexed":true}}'

# rating — pfloat for sorting
curl -X POST -H 'Content-type:application/json' \
  "http://localhost:8983/solr/ecommerce/schema" \
  -d '{"add-field": {"name":"rating", "type":"pfloat", "stored":true, "indexed":true}}'

# stock — pint for integer queries
curl -X POST -H 'Content-type:application/json' \
  "http://localhost:8983/solr/ecommerce/schema" \
  -d '{"add-field": {"name":"stock", "type":"pint", "stored":true, "indexed":true}}'

# description — text_general for full-text search
curl -X POST -H 'Content-type:application/json' \
  "http://localhost:8983/solr/ecommerce/schema" \
  -d '{"add-field": {"name":"description", "type":"text_general", "stored":true, "indexed":true}}'

# tags — text_general
curl -X POST -H 'Content-type:application/json' \
  "http://localhost:8983/solr/ecommerce/schema" \
  -d '{"add-field": {"name":"tags", "type":"text_general", "stored":true, "indexed":true}}'

# Verify all fields were added
curl -s "http://localhost:8983/solr/ecommerce/schema/fields" | python3 -m json.tool
```

---

### Phase 5 — Index the Dataset

Upload the CSV file into Solr:

```bash
curl "http://localhost:8983/solr/ecommerce/update?commit=true&separator=%2C&fieldnames=id,title,category,brand,price,rating,stock,description,tags&overwrite=true&wt=json" \
  -H "Content-type:application/csv" \
  --data-binary @/home/rvfpga/ecommerce_products.csv
```

Verify all 1,000 documents were indexed:

```bash
curl -s "http://localhost:8983/solr/ecommerce/select?q=*:*&rows=0&wt=json" | python3 -m json.tool | head -10
```

You should see `"numFound": 1000` in the output.

---

### Phase 6 — Run the Flask Web App

```bash
cd ~/ecommerce_search
python3 app.py
```

Open your browser and go to: **http://localhost:5000**

---

## Dataset Description

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Unique product ID (1–1000) |
| `title` | Text | Product name (brand + adjective + noun) |
| `category` | String | One of 8 categories |
| `brand` | String | Brand name per category |
| `price` | Decimal | $5.99 to $1,499.99 |
| `rating` | Float | 1.0 to 5.0 star rating |
| `stock` | Integer | 0 to 500 units in stock |
| `description` | Text | Product description (10 templates) |
| `tags` | Text | Pipe-separated: sale, trending, eco-friendly, etc. |

**Categories:** Electronics, Books, Clothing, Sports, Home & Kitchen, Toys, Beauty, Automotive  
**Total Records:** 1,000 | **Random Seed:** 42 (fully reproducible)

---

## Solr Queries Reference

| # | Query Type | Description |
|---|-----------|-------------|
| 1 | Basic Full-Text Search | Search all fields for keyword "Samsung" |
| 2 | Field-Specific Search | Search only `title` field for "Laptop" |
| 3 | Filter Query (fq) | Get all Electronics category products |
| 4 | Faceted Search | Count products per category and brand |
| 5 | Price Range Filter | Products priced between $100 and $500 |
| 6 | Sorting | Sort by rating descending; sort by price ascending |
| 7 | Highlighting | Highlight matched word "durable" in description |
| 8 | Combined Query | Text + filter + sort + facets + highlight together |
| 9 | Wildcard Search | Match all titles starting with "Sam*" |
| 10 | Relevance Boosting | Boost title matches 3x over description matches |

---

## Web Application Features

| Feature | Description |
|---------|-------------|
| Search Bar | Free-text search across title, description, brand, and tags |
| Autocomplete | Real-time suggestions as user types (debounced 250ms) |
| Category Facets | Click to filter results by product category |
| Brand Facets | Click to filter results by brand name |
| Price Range Filter | Enter min/max price and click Apply |
| Sort Options | Relevance / Price low-to-high / Price high-to-low / Rating |
| Search Highlighting | Matched terms highlighted in result cards |
| Pagination | 10 results per page with numbered navigation |
| Responsive Layout | Works on desktop and mobile browsers |

---

## Service URLs

| Service | URL |
|---------|-----|
| Solr Admin Panel | http://localhost:8983/solr |
| Solr ecommerce Core | http://localhost:8983/solr/#/ecommerce |
| Flask Web Application | http://localhost:5000 |

---

## Restarting Services

If your machine reboots, restart both services:

```bash
# Restart Solr
/opt/solr/bin/solr start

# Restart Flask (in a new terminal)
cd ~/ecommerce_search && python3 app.py
```

---

## Checklist — Lab Deliverables

### Task 1 — Solr Indexing and Search
- [x] Apache Solr installed and configured
- [x] `ecommerce` Solr core created
- [x] Schema configured with 8 typed fields
- [x] 1,000-product CSV dataset generated
- [x] Dataset indexed into Solr (numFound: 1000 confirmed)
- [x] 10 different search queries executed and documented
- [x] Filtering, sorting, facets, and highlighting demonstrated

### Task 2 — Web Application
- [x] Flask backend with Solr proxy integration
- [x] Search bar with query support
- [x] Autocomplete suggestions
- [x] Category and brand faceted navigation
- [x] Price range filter
- [x] Sort options dropdown
- [x] Search term highlighting in results
- [x] Pagination (10 items/page)
- [x] Responsive UI design

---