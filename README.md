# 🏢 Address Building Enrichment Pipeline

A Python-based pipeline for cleaning, standardising, and enriching unstructured addresses by extracting buildings, landmarks, streets, and generating structured output suitable for analytics and geospatial applications.

---

## 📌 Project Overview

Raw addresses often contain inconsistent formats, abbreviations, punctuation, mobile numbers, and missing information, making them difficult to analyze.

This project automates the address enrichment process using a rule-based approach to:

* Extract building names
* Standardize building formats
* Clean building names
* Extract landmarks
* Extract street names
* Generate clean addresses
* Classify buildings
* Produce audit remarks
* Export structured output in Parquet format

---

## 🚀 Features

* ✅ Building extraction
* ✅ Building name standardization
* ✅ Building sanity checks
* ✅ Landmark extraction
* ✅ Street extraction
* ✅ Address cleaning
* ✅ Duplicate handling
* ✅ Building categorization
* ✅ Audit remark generation
* ✅ Parquet output generation

---

## 🛠️ Tech Stack

| Technology | Purpose                     |
| ---------- | --------------------------- |
| Python     | Core Programming            |
| Pandas     | Data Processing             |
| Polars     | High Performance Processing |
| Regex      | Pattern Matching            |
| GeoPandas  | Geospatial Processing       |
| Shapely    | Geometry Operations         |
| NumPy      | Numerical Processing        |

---

## 📂 Project Structure

```
Address-Building-Enrichment/
│
├── README.md
├── requirements.txt
│
|── init.py
├── audit.py
├── building.py
├── landmark.py
├── cleaning.py
├── config.py
├── cross_field.py
├── invalid_keywords.py
├── dedup.py
├── geo.py
├── pipeline.py
│
├── dataset/
│   ├── sample_input.xlxs
│   └── sample_output.xlxs
│
├── images/
│   ├── workflow.png

----
```

## 🔄 Processing Workflow

The pipeline follows the sequence below:

1. Read input address dataset
2. Extract pincode
3. Generate full building format
4. Clean building names
5. Perform building sanity validation
6. Extract landmark
7. Extract street
8. Generate building remarks
9. Generate clean address
10. Classify building
11. Add audit remarks
12. Export final dataset (.parquet)

---

## 📊 Output Columns

| Column               | Description                  |
| -------------------- | ---------------------------- |
| output_pincode       | prdicted pincode            |
| full_building_format | Standardized building format |
| output building      | extracted building name      
| Extracted_Landmark     | Extracted landmark           |
| Extracted_Street     | Extracted street             |     
| building_remark      | Building quality remarks     |
| output_address       | Final cleaned address        |
| building_category    | Building category            |
| type_flag            | Building type                |
| audit_remarks        | Validation remarks           |
| area                 | Predict Area                 |

## 📥 Sample Input

| Raw Address                                   |
| Shop No. 136, Bhai Veer Singh Marg Shopping Comple |
| 10, PVR Plaza Complex, Connaught Circus, New Delhi |

---

## 📤 Sample Output

| Building                             | Landmark         | Clean Address                                         |
| -----------                          | ---------        | -------------                                         |
| Bhai Veer Singh Marg Shopping Comple | None             | Shop No. 136, Bhai Veer Singh Marg Shopping Complex   |
| PVR Plaza Complex                    | Connaught Circus | 10, PVR Plaza Complex, Connaught Circus, New Delhi    |

---

##  Workflow Diagram

> Add the workflow diagram inside the **images** folder.

```
images/workflow.png
```

---

##  Results

* Automated address standardisation
* Reduced manual address cleaning effort
* Improved building extraction consistency
* Generated structured outputs for downstream analytics
* Produced audit-ready enriched datasets

---

## ▶️ How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline:

```bash
python main.py
```

---

## 📁 Output

The processed dataset is exported as:

```
output.parquet
```

---

---

## 👤 Author

**Ajmal**

Data Analyst | Python | SQL | BigQuery | Looker Studio | GeoPandas
