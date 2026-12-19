<div align="center">

# 🩺 MedAssist: Semantic Smart Medical Assistant

### A medical knowledge web app built on a Semantic Web stack.

Search diseases, check symptoms, see medications with safety warnings and the right specialist, book appointments and export a PDF report. All medical knowledge lives in an **RDF/OWL ontology** and is queried with **SPARQL**.

![Python](https://img.shields.io/badge/Python-Flask-3776ab?style=for-the-badge&logo=python&logoColor=white)
![RDF](https://img.shields.io/badge/RDF%20%2F%20OWL-ontology-0f766e?style=for-the-badge)
![SPARQL](https://img.shields.io/badge/SPARQL-queries-7c3aed?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-users%20%26%20history-003b57?style=for-the-badge&logo=sqlite&logoColor=white)

</div>

> Built for **TSW6223 Semantic Web** at Multimedia University (MMU), Malaysia.
> ⚠️ Educational project. It does not give medical advice.

---

## Features

| | |
|---|---|
| **Disease search** | 20 diseases across cardiology, neurology, pulmonology, endocrinology, infectious disease and more. |
| **Symptom checker** | Enter symptoms separated by commas and get matching diseases ranked by a match score from the ontology. |
| **Medications with warnings** | Each drug carries a safety note, for example "Avoid grapefruit juice" for Amlodipine. |
| **Right specialist** | Every disease links to a doctor and specialty through the ontology. |
| **Medical file analyzer** | Upload a file and the app matches it to related diseases. |
| **Patient accounts** | Register and log in as a patient or doctor (passwords hashed with Werkzeug). |
| **Appointments and reminders** | Book a visit with the suggested specialist and save medicine reminders. |
| **Doctor dashboard** | Doctors see appointments, update their status and view statistics. |
| **PDF report** | Export a styled report of any disease with ReportLab. |
| **Search history** | Logged-in users can revisit what they looked up. |
| **English / Arabic** | One-click language switch, plus voice input and read-aloud in the browser. |

## Ontology design

```mermaid
classDiagram
    class Disease {
      diseaseName
      description
      severity
      prevention
      affectedAge
    }
    class Drug {
      drugName
      warning
    }
    class Doctor {
      doctorName
      specialty
    }
    class Symptom {
      symptomName
    }
    Disease --> Drug : hasDrug
    Disease --> Doctor : hasDoctor
    Disease --> Symptom : hasSymptom
```

Namespace: `http://healthcare.org/medical#` (prefix `med:`). The graph is built with **rdflib** in `ontology.py`, with OWL classes, object properties and datatype properties.

The disease lookup in `ontology.py` (shortened):

```sparql
PREFIX med: <http://healthcare.org/medical#>
SELECT ?drugName ?warning ?doctorName ?symptomName ?description ?severity
WHERE {
  ?disease med:diseaseName "Diabetes"^^<http://www.w3.org/2001/XMLSchema#string> .
  OPTIONAL { ?disease med:description ?description . }
  OPTIONAL { ?disease med:severity ?severity . }
  OPTIONAL { ?disease med:hasDrug ?drug . ?drug med:drugName ?drugName . ?drug med:warning ?warning . }
  OPTIONAL { ?disease med:hasDoctor ?doctor . ?doctor med:doctorName ?doctorName . }
  OPTIONAL { ?disease med:hasSymptom ?symptom . ?symptom med:symptomName ?symptomName . }
}
```

The symptom checker runs one SPARQL query per disease and scores each match as the share of that disease's symptoms you entered.

## Architecture

```
Browser (HTML/CSS/JS)
      │  fetch JSON
      ▼
Flask app ──▶ ontology.py (rdflib graph + SPARQL)   ← medical knowledge
   │
   ├──▶ auth.py / doctor.py (Flask blueprints)
   └──▶ models.py (SQLAlchemy + SQLite)              ← users, history, appointments, reminders
```

## Routes

| Area | Endpoints |
|---|---|
| Pages | `GET /`, `GET /login`, `GET /register`, `GET /doctor/dashboard` |
| Knowledge | `POST /search`, `POST /symptoms`, `POST /upload`, `POST /export_pdf` |
| Patient | `POST /book_appointment`, `GET /my_appointments`, `POST /save_reminder`, `GET /my_reminders`, `GET /my_history` |
| Doctor | `GET /doctor/appointments`, `POST /doctor/appointment/<id>/status`, `GET /doctor/stats` |
| Auth | `POST /login`, `POST /register`, `GET /logout`, `GET /current_user_info` |

## Run locally

```bash
git clone https://github.com/moustafa55-6/TSW6223-Semantic-MedAssist.git
cd TSW6223-Semantic-MedAssist
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000. The SQLite database is created automatically.

## Project structure

```
.
├── app.py              # Flask app, search, symptoms, appointments, PDF export
├── ontology.py         # RDF/OWL ontology and SPARQL queries (rdflib)
├── models.py           # SQLAlchemy models
├── auth.py             # register / login / logout
├── doctor.py           # doctor dashboard API
├── templates/          # Jinja2 pages
├── static/style.css
└── requirements.txt
```

## Author

**Mostafa Alshikh Ali** · BCS (Hons) Artificial Intelligence, Multimedia University (MMU), Malaysia

[Portfolio](https://moustafa55-6.github.io) · [LinkedIn](https://www.linkedin.com/in/mostafa-alshikh-ali-aa359b36b) · [GitHub](https://github.com/moustafa55-6)
