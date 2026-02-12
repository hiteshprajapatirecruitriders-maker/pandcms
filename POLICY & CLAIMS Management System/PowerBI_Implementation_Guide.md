# Power BI Dashboard Implementation Guide
## AI-Powered P&C Insurance Analytics

---

## 📊 Table of Contents
1. [Data Import](#data-import)
2. [Data Model & Relationships](#data-model)
3. [DAX Measures](#dax-measures)
4. [Visualizations](#visualizations)
5. [Dashboard Pages](#dashboard-pages)

---

## 1. Data Import <a id="data-import"></a>

### Step 1: Import Excel File
1. Open Power BI Desktop
2. Click **Get Data** → **Excel Workbook**
3. Select `PowerBI_Data_Export.xlsx`
4. Import all sheets:
   - ✅ Customers
   - ✅ Policies
   - ✅ Claims
   - ✅ Agents
   - ✅ Payments
   - ✅ Fact_Claims_Analysis
   - ✅ KPI_Summary

### Step 2: Data Type Configuration
Configure data types for each table:

**Customers Table:**
- customer_id: Whole Number
- credit_score: Whole Number
- date_of_birth: Date
- registration_date: Date/Time

**Policies Table:**
- policy_id: Whole Number
- issue_date, effective_date, expiry_date: Date
- premium_amount, coverage_amount, deductible: Decimal Number
- risk_score, underwriting_score: Decimal Number

**Claims Table:**
- claim_id: Whole Number
- incident_date, filed_date: Date
- claim_amount, approved_amount, settled_amount: Decimal Number
- fraud_score: Decimal Number
- fraud_flag: Boolean

---

## 2. Data Model & Relationships <a id="data-model"></a>

### Relationship Diagram

```
Customers (1) ─────→ (*) Policies
    │                      │
    │                      │
    └────→ (*) Claims ←────┘
                │
                └────→ (*) Payments

Agents (1) ─────→ (*) Policies
```

### Create Relationships

#### In Power BI Model View:

1. **Customers to Policies**
   - From: Customers[customer_id]
   - To: Policies[customer_id]
   - Cardinality: One-to-Many (1:*)
   - Cross-filter: Single

2. **Policies to Claims**
   - From: Policies[policy_id]
   - To: Claims[policy_id]
   - Cardinality: One-to-Many (1:*)
   - Cross-filter: Both

3. **Customers to Claims**
   - From: Customers[customer_id]
   - To: Claims[customer_id]
   - Cardinality: One-to-Many (1:*)
   - Cross-filter: Single

4. **Agents to Policies**
   - From: Agents[agent_id]
   - To: Policies[agent_id]
   - Cardinality: One-to-Many (1:*)
   - Cross-filter: Both

5. **Policies to Payments**
   - From: Policies[policy_id]
   - To: Payments[policy_id]
   - Cardinality: One-to-Many (1:*)
   - Cross-filter: Single

### Create Date Table (Calendar Dimension)

```DAX
Calendar = 
ADDCOLUMNS(
    CALENDAR(
        DATE(2020, 1, 1), 
        DATE(2026, 12, 31)
    ),
    "Year", YEAR([Date]),
    "Month", FORMAT([Date], "MMM"),
    "MonthNum", MONTH([Date]),
    "Quarter", "Q" & FORMAT([Date], "Q"),
    "YearMonth", FORMAT([Date], "YYYY-MM"),
    "WeekDay", FORMAT([Date], "ddd"),
    "WeekNum", WEEKNUM([Date])
)
```

Link Calendar to:
- Policies[issue_date]
- Claims[filed_date]
- Payments[payment_date]

---

## 3. DAX Measures <a id="dax-measures"></a>

Create a new **Measures** table for all calculations:

### Policy Measures

```DAX
// Total Policies
Total Policies = COUNTROWS(Policies)

// Active Policies
Active Policies = 
CALCULATE(
    COUNTROWS(Policies),
    Policies[status] = "Active"
)

// Policy Activation Rate
Policy Activation Rate = 
DIVIDE(
    [Active Policies],
    [Total Policies],
    0
)

// Total Premium
Total Premium = SUM(Policies[premium_amount])

// Average Premium
Average Premium = AVERAGE(Policies[premium_amount])

// Premium Growth MoM
Premium Growth MoM = 
VAR CurrentMonth = [Total Premium]
VAR PreviousMonth = 
    CALCULATE(
        [Total Premium],
        DATEADD(Calendar[Date], -1, MONTH)
    )
RETURN
    DIVIDE(
        CurrentMonth - PreviousMonth,
        PreviousMonth,
        0
    )
```

### Claims Measures

```DAX
// Total Claims
Total Claims = COUNTROWS(Claims)

// Pending Claims
Pending Claims = 
CALCULATE(
    COUNTROWS(Claims),
    Claims[status] IN {"Filed", "Under Review", "Investigating"}
)

// Settled Claims
Settled Claims = 
CALCULATE(
    COUNTROWS(Claims),
    Claims[status] = "Settled"
)

// Total Claims Amount
Total Claims Amount = SUM(Claims[claim_amount])

// Total Claims Paid
Total Claims Paid = SUM(Claims[settled_amount])

// Average Claim Amount
Average Claim Amount = AVERAGE(Claims[claim_amount])

// Claims Settlement Rate
Claims Settlement Rate = 
DIVIDE(
    [Settled Claims],
    [Total Claims],
    0
)

// Average Processing Days
Average Processing Days = 
AVERAGE(
    DATEDIFF(
        Claims[incident_date],
        Claims[filed_date],
        DAY
    )
)
```

### Financial Measures

```DAX
// Loss Ratio
Loss Ratio = 
DIVIDE(
    [Total Claims Paid],
    [Total Premium],
    0
)

// Combined Ratio (simplified)
Combined Ratio = 
[Loss Ratio] + 0.35  // 35% estimated expense ratio

// Profit Margin
Profit Margin = 
1 - [Combined Ratio]

// Revenue Per Policy
Revenue Per Policy = 
DIVIDE(
    [Total Premium],
    [Total Policies],
    0
)
```

### Fraud Detection Measures

```DAX
// Fraud Cases
Fraud Cases = 
CALCULATE(
    COUNTROWS(Claims),
    Claims[fraud_flag] = TRUE
)

// Fraud Rate
Fraud Rate = 
DIVIDE(
    [Fraud Cases],
    [Total Claims],
    0
)

// Fraud Amount Detected
Fraud Amount Detected = 
CALCULATE(
    SUM(Claims[claim_amount]),
    Claims[fraud_flag] = TRUE
)

// ML Accuracy (from test data)
ML Model Accuracy = 0.925  // 92.5%

// Estimated Fraud Prevented
Estimated Fraud Prevented = 
[Fraud Amount Detected] * [ML Model Accuracy]
```

### Customer Measures

```DAX
// Total Customers
Total Customers = COUNTROWS(Customers)

// High Risk Customers
High Risk Customers = 
CALCULATE(
    COUNTROWS(Customers),
    Customers[risk_category] = "High"
)

// Average Credit Score
Average Credit Score = AVERAGE(Customers[credit_score])

// Customer Lifetime Value
Customer LTV = 
SUMX(
    Customers,
    CALCULATE(SUM(Policies[premium_amount]))
)
```

### Agent Performance Measures

```DAX
// Total Agents
Total Agents = COUNTROWS(Agents)

// Policies Per Agent
Policies Per Agent = 
DIVIDE(
    [Total Policies],
    [Total Agents],
    0
)

// Top Agent Premium
Top Agent Premium = 
MAXX(
    SUMMARIZE(
        Policies,
        Agents[agent_id],
        "AgentPremium", [Total Premium]
    ),
    [AgentPremium]
)
```

---

## 4. Visualizations <a id="visualizations"></a>

### Color Scheme
Use consistent colors:
- **Primary:** #667eea (Purple-Blue)
- **Secondary:** #764ba2 (Purple)
- **Success:** #48bb78 (Green)
- **Warning:** #ed8936 (Orange)
- **Danger:** #f56565 (Red)
- **Info:** #4299e1 (Blue)

### Recommended Visuals by Type

#### KPI Cards
- **Card Visual** for:
  - Total Policies
  - Total Premium
  - Loss Ratio
  - Fraud Rate
  
Format:
- Font: Segoe UI
- Size: 48pt (value), 14pt (label)
- Background: White with colored left border

#### Charts

**1. Clustered Bar Chart**
- Premium by Policy Type
- Claims by Status
- Top 10 Agents by Premium

**2. Line Chart**
- Premium Trend Over Time (Monthly)
- Claims Trend Over Time
- Loss Ratio Trend

**3. Pie/Donut Chart**
- Policy Type Distribution
- Customer Risk Category
- Claims Status Distribution

**4. Stacked Area Chart**
- Premium vs Claims Over Time
- Policy Issuance Trend

**5. Scatter Plot**
- Credit Score vs Premium Amount
- Risk Score vs Claim Amount

**6. Map Visual**
- Policies by State (use Customers[state])
- Premium Heatmap by Geography

**7. Table Visual**
- Top 10 High-Value Claims
- Fraud Cases Detail
- Agent Performance Ranking

---

## 5. Dashboard Pages <a id="dashboard-pages"></a>

### Page 1: Executive Overview

**Layout:**
```
┌─────────────────────────────────────────────┐
│           EXECUTIVE DASHBOARD               │
├──────┬──────┬──────┬──────┬──────┬─────────┤
│ KPI 1│ KPI 2│ KPI 3│ KPI 4│ KPI 5│  KPI 6  │
├──────┴──────┴──────┴──────┴──────┴─────────┤
│  Premium Trend (Line)  │  Policy Mix (Pie) │
├────────────────────────┼───────────────────┤
│  Loss Ratio Trend      │  Top Agents (Bar) │
└────────────────────────┴───────────────────┘
```

**KPI Cards:**
1. Total Policies (with MoM growth %)
2. Total Premium Revenue
3. Pending Claims
4. Loss Ratio
5. Fraud Detection Rate
6. Customer Satisfaction

**Slicers:**
- Date Range (Calendar[Date])
- Policy Type
- Region (Agents[region])

---

### Page 2: Policy Analytics

**Visuals:**
1. **Clustered Column Chart:** Policies by Type and Status
2. **Line Chart:** Policy Issuance Trend (Monthly)
3. **Stacked Bar Chart:** Premium by Policy Type
4. **Map:** Geographic Distribution
5. **Table:** Top 10 Policies by Premium
6. **Gauge:** Policy Activation Rate

**Filters:**
- Policy Type
- Status
- Date Range
- Agent

---

### Page 3: Claims Intelligence

**Visuals:**
1. **Clustered Bar Chart:** Claims by Status
2. **Line & Stacked Column:** Claims Count and Amount Over Time
3. **Waterfall Chart:** Claims Flow (Filed → Settled)
4. **Scatter Plot:** Claim Amount vs Processing Days
5. **Table:** High-Value Claims (>$30K)
6. **KPI Card:** Average Processing Time

**Filters:**
- Claim Type
- Status
- Date Range
- Fraud Flag

---

### Page 4: Fraud Detection Dashboard

**Visuals:**
1. **Card:** ML Model Accuracy (92.5%)
2. **Card:** Fraud Cases Detected
3. **Card:** Estimated Fraud Prevented ($)
4. **Line Chart:** Fraud Detection Trend
5. **Scatter Plot:** Fraud Score vs Claim Amount
6. **Table:** High-Risk Claims (fraud_score > 7.5)
7. **Donut Chart:** Fraud Distribution by Claim Type
8. **Clustered Bar:** Fraud Indicators Analysis

**Conditional Formatting:**
- Fraud Score: Red (>7.5), Yellow (5-7.5), Green (<5)

---

### Page 5: Financial Performance

**Visuals:**
1. **Multi-row Card:** Key Financial Metrics
   - Total Premium
   - Total Claims Paid
   - Loss Ratio
   - Combined Ratio
   - Profit Margin

2. **Waterfall Chart:** Premium Revenue Breakdown
3. **Line Chart:** Loss Ratio Trend by Quarter
4. **Clustered Column:** Premium vs Claims by Policy Type
5. **Area Chart:** Cumulative Premium and Claims
6. **Table:** Loss Ratio by Policy Type

---

### Page 6: Agent Performance

**Visuals:**
1. **Clustered Bar:** Top 10 Agents by Premium
2. **Scatter Plot:** Performance Rating vs Policies Sold
3. **Map:** Agents by Region
4. **Table:** Agent Ranking (sortable)
   - Agent Name
   - Policies Sold
   - Total Premium
   - Performance Rating
5. **KPI Cards:** 
   - Total Agents
   - Average Performance Rating
   - Policies Per Agent

---

## 6. Formatting Best Practices

### Theme
1. Go to **View → Themes → Customize Current Theme**
2. Set colors to match brand:
   - Primary: #667eea
   - Accent: #764ba2
   - Success: #48bb78
   - Warning: #ed8936
   - Danger: #f56565

### Fonts
- **Titles:** Segoe UI Bold, 16pt
- **Headers:** Segoe UI Semibold, 14pt
- **Body:** Segoe UI, 11pt
- **KPI Values:** Segoe UI Bold, 48pt

### Background
- Dashboard Background: Light gray (#f7fafc)
- Visual Background: White (#ffffff)
- Borders: Light gray (#e2e8f0)

---

## 7. Publish & Share

### Publishing Steps
1. **File → Publish → Publish to Power BI**
2. Select workspace
3. Wait for publish to complete

### Create App
1. Go to Power BI Service
2. Navigate to workspace
3. Click **Create App**
4. Configure:
   - App name: "P&C Insurance Analytics"
   - Description: "Executive dashboard for insurance operations"
   - Add all pages
5. **Publish App**

### Schedule Refresh
1. Go to dataset settings
2. **Schedule Refresh**
3. Set frequency: Daily at 6:00 AM
4. Add data source credentials

---

## 8. Sample DAX Queries for Testing

Test your measures with these queries:

```DAX
// Test Loss Ratio Calculation
EVALUATE
SUMMARIZE(
    Policies,
    Policies[policy_type],
    "Premium", [Total Premium],
    "Claims", [Total Claims Paid],
    "Loss Ratio", [Loss Ratio]
)

// Top 10 Agents
EVALUATE
TOPN(
    10,
    SUMMARIZE(
        Policies,
        Agents[first_name],
        Agents[last_name],
        "Premium", [Total Premium],
        "Policies", [Total Policies]
    ),
    [Premium],
    DESC
)

// Fraud Analysis
EVALUATE
SUMMARIZE(
    Claims,
    Claims[claim_type],
    "Total Claims", [Total Claims],
    "Fraud Cases", [Fraud Cases],
    "Fraud Rate", [Fraud Rate]
)
```

---

## 9. Troubleshooting

### Common Issues:

**Issue:** Relationships not working
- **Solution:** Check data types match (customer_id should be Whole Number in both tables)

**Issue:** Measures returning blank
- **Solution:** Verify table relationships are active, check for null values

**Issue:** Date filters not working
- **Solution:** Ensure Calendar table is linked to all date columns

**Issue:** Performance slow
- **Solution:** 
  - Disable auto date/time
  - Use DirectQuery only if needed
  - Optimize DAX (avoid calculated columns)

---

## 10. Next Steps

✅ Import data into Power BI
✅ Create relationships
✅ Build measures
✅ Create visualizations
✅ Format dashboard
✅ Publish to service
✅ Schedule refresh
✅ Share with stakeholders

---

**Last Updated:** February 2026
**Version:** 1.0
**Contact:** Data Analytics Team
