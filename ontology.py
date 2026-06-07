from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal
from rdflib.namespace import XSD

g = Graph()
MED = Namespace("http://healthcare.org/medical#")
g.bind("med", MED)
g.bind("owl", OWL)
g.bind("rdfs", RDFS)

g.add((MED.Disease, RDF.type, OWL.Class))
g.add((MED.Drug, RDF.type, OWL.Class))
g.add((MED.Doctor, RDF.type, OWL.Class))
g.add((MED.Symptom, RDF.type, OWL.Class))
g.add((MED.hasDrug, RDF.type, OWL.ObjectProperty))
g.add((MED.hasDrug, RDFS.domain, MED.Disease))
g.add((MED.hasDrug, RDFS.range, MED.Drug))
g.add((MED.hasDoctor, RDF.type, OWL.ObjectProperty))
g.add((MED.hasDoctor, RDFS.domain, MED.Disease))
g.add((MED.hasDoctor, RDFS.range, MED.Doctor))
g.add((MED.hasSymptom, RDF.type, OWL.ObjectProperty))
g.add((MED.hasSymptom, RDFS.domain, MED.Disease))
g.add((MED.hasSymptom, RDFS.range, MED.Symptom))
g.add((MED.drugName, RDF.type, OWL.DatatypeProperty))
g.add((MED.diseaseName, RDF.type, OWL.DatatypeProperty))
g.add((MED.doctorName, RDF.type, OWL.DatatypeProperty))
g.add((MED.symptomName, RDF.type, OWL.DatatypeProperty))
g.add((MED.warning, RDF.type, OWL.DatatypeProperty))
g.add((MED.specialty, RDF.type, OWL.DatatypeProperty))
g.add((MED.description, RDF.type, OWL.DatatypeProperty))
g.add((MED.severity, RDF.type, OWL.DatatypeProperty))
g.add((MED.prevention, RDF.type, OWL.DatatypeProperty))
g.add((MED.affectedAge, RDF.type, OWL.DatatypeProperty))

def add_disease(name, drugs, doctor, specialty, symptoms, description="", severity="Moderate", prevention="", affected_age="All ages"):
    d = MED[name.replace(" ", "_")]
    g.add((d, RDF.type, MED.Disease))
    g.add((d, MED.diseaseName, Literal(name, datatype=XSD.string)))
    g.add((d, MED.description, Literal(description, datatype=XSD.string)))
    g.add((d, MED.severity, Literal(severity, datatype=XSD.string)))
    g.add((d, MED.prevention, Literal(prevention, datatype=XSD.string)))
    g.add((d, MED.affectedAge, Literal(affected_age, datatype=XSD.string)))
    for drug, warning in drugs:
        dr = MED[drug.replace(" ", "_")]
        g.add((dr, RDF.type, MED.Drug))
        g.add((dr, MED.drugName, Literal(drug, datatype=XSD.string)))
        g.add((dr, MED.warning, Literal(warning, datatype=XSD.string)))
        g.add((d, MED.hasDrug, dr))
    doc = MED[doctor.replace(" ", "_").replace(".", "")]
    g.add((doc, RDF.type, MED.Doctor))
    g.add((doc, MED.doctorName, Literal(doctor, datatype=XSD.string)))
    g.add((doc, MED.specialty, Literal(specialty, datatype=XSD.string)))
    g.add((d, MED.hasDoctor, doc))
    for i, sym in enumerate(symptoms):
        s = MED[f"{name.replace(' ', '_')}_S{i}"]
        g.add((s, RDF.type, MED.Symptom))
        g.add((s, MED.symptomName, Literal(sym, datatype=XSD.string)))
        g.add((d, MED.hasSymptom, s))

add_disease("Diabetes",[("Metformin","Avoid alcohol"),("Insulin","Monitor blood sugar regularly")],"Dr. Sarah - Endocrinologist","Endocrinology",["Excessive thirst","Fatigue","Frequent urination","Blurred vision"],"A chronic condition affecting how the body processes blood sugar.","High","Exercise regularly, maintain healthy weight, avoid sugary foods","Adults 40+")
add_disease("Hypertension",[("Amlodipine","Avoid grapefruit juice"),("Lisinopril","Monitor kidney function")],"Dr. Ahmed - Cardiologist","Cardiology",["Severe headache","Dizziness","Chest pain","Shortness of breath"],"A condition where blood pressure in the arteries is persistently elevated.","High","Reduce salt intake, exercise, avoid stress","Adults 30+")
add_disease("Asthma",[("Salbutamol","Do not exceed 4 puffs per day"),("Fluticasone","Rinse mouth after use")],"Dr. Lina - Pulmonologist","Pulmonology",["Wheezing","Shortness of breath","Chest tightness","Coughing at night"],"A condition in which airways narrow and produce extra mucus.","Moderate","Avoid triggers, use air purifier, get vaccinated","All ages")
add_disease("COVID-19",[("Remdesivir","Monitor liver function"),("Dexamethasone","Avoid in diabetic patients")],"Dr. Omar - Infectious Disease Specialist","Infectious Disease",["Fever","Dry cough","Loss of taste or smell","Fatigue"],"An infectious disease caused by the SARS-CoV-2 virus.","High","Vaccination, wear mask, wash hands frequently","All ages")
add_disease("Migraine",[("Sumatriptan","Max 2 days per week"),("Ibuprofen","Take with food")],"Dr. Nora - Neurologist","Neurology",["Throbbing headache","Nausea","Sensitivity to light","Visual disturbances"],"A neurological condition causing intense recurring headaches.","Moderate","Avoid triggers like caffeine, maintain sleep schedule","Adults 18-50")
add_disease("Depression",[("Fluoxetine","May take 4 weeks to work"),("Sertraline","Do not stop suddenly")],"Dr. Khalid - Psychiatrist","Psychiatry",["Persistent sadness","Loss of interest","Sleep problems","Difficulty concentrating"],"A mental health disorder characterized by persistent low mood.","High","Regular exercise, social support, therapy","All ages")
add_disease("Pneumonia",[("Amoxicillin","Complete the full course"),("Azithromycin","Take on empty stomach")],"Dr. Rania - Pulmonologist","Pulmonology",["High fever","Productive cough","Chest pain when breathing","Chills"],"An infection that inflames air sacs in one or both lungs.","High","Vaccination, avoid smoking, wash hands","Elderly & Children")
add_disease("Anemia",[("Ferrous Sulfate","Take with vitamin C"),("Folic Acid","Avoid with methotrexate")],"Dr. Hassan - Hematologist","Hematology",["Fatigue","Pale skin","Shortness of breath","Cold hands"],"A condition where blood lacks enough healthy red blood cells.","Moderate","Eat iron-rich foods, vitamin C, avoid tea with meals","Women & Elderly")
add_disease("Arthritis",[("Naproxen","Take with food"),("Methotrexate","Regular blood tests required")],"Dr. Mona - Rheumatologist","Rheumatology",["Joint pain","Swelling","Morning stiffness","Reduced range of motion"],"Inflammation of one or more joints causing pain and stiffness.","Moderate","Stay active, maintain healthy weight, avoid joint injury","Adults 50+")
add_disease("Tuberculosis",[("Isoniazid","Take on empty stomach"),("Rifampicin","Urine may turn orange")],"Dr. Faris - Pulmonologist","Pulmonology",["Persistent cough","Night sweats","Weight loss","Coughing blood"],"A potentially serious infectious disease mainly affecting the lungs.","High","BCG vaccination, avoid close contact with infected persons","All ages")
add_disease("Malaria",[("Chloroquine","Take with food"),("Artemether","Complete full treatment")],"Dr. Sana - Infectious Disease Specialist","Infectious Disease",["High fever with chills","Headache","Muscle pain","Nausea"],"A life-threatening disease caused by parasites transmitted by mosquitoes.","High","Use mosquito nets, insect repellent, antimalarial medication","All ages")
add_disease("Kidney Disease",[("Furosemide","Monitor potassium levels"),("Erythropoietin","Monitor blood pressure")],"Dr. Tariq - Nephrologist","Nephrology",["Swelling in legs","Fatigue","Decreased urination","Back pain"],"A condition where kidneys cannot filter blood properly.","High","Control blood pressure, avoid NSAIDs, stay hydrated","Adults 40+")
add_disease("Thyroid Disorder",[("Levothyroxine","Take on empty stomach in morning"),("Methimazole","Monitor thyroid levels monthly")],"Dr. Hala - Endocrinologist","Endocrinology",["Weight changes","Fatigue","Hair loss","Temperature sensitivity"],"A condition affecting the thyroid gland hormone production.","Moderate","Regular thyroid checkups, iodine-balanced diet","Adults")
add_disease("Alzheimer",[("Donepezil","Take at bedtime"),("Memantine","Start with low dose")],"Dr. Walid - Neurologist","Neurology",["Memory loss","Confusion","Difficulty speaking","Mood changes"],"A progressive neurological disorder that destroys memory and thinking skills.","High","Mental exercises, social engagement, healthy diet","Elderly 65+")
add_disease("Cancer",[("Paclitaxel","Monitor for allergic reactions"),("Cisplatin","Stay well hydrated")],"Dr. Layla - Oncologist","Oncology",["Unexplained weight loss","Fatigue","Persistent pain","Lumps or swelling"],"A group of diseases involving abnormal cell growth.","Critical","Regular screening, avoid smoking, healthy lifestyle","Adults 40+")
add_disease("Hepatitis B",[("Tenofovir","Monitor kidney function monthly"),("Entecavir","Do not stop without doctor advice")],"Dr. Ziad - Hepatologist","Hepatology",["Jaundice","Abdominal pain","Dark urine","Loss of appetite"],"A serious liver infection caused by the hepatitis B virus.","High","Vaccination, avoid sharing needles, safe sex","All ages")
add_disease("Epilepsy",[("Valproate","Avoid in pregnancy"),("Levetiracetam","May cause mood changes")],"Dr. Rana - Neurologist","Neurology",["Seizures","Temporary confusion","Uncontrollable movements","Loss of consciousness"],"A neurological disorder marked by sudden recurrent seizures.","High","Take medication consistently, avoid sleep deprivation","All ages")
add_disease("Stroke",[("Aspirin","Take daily with food"),("Warfarin","Regular INR monitoring required")],"Dr. Bilal - Neurologist","Neurology",["Sudden numbness","Trouble speaking","Severe headache","Vision problems"],"A medical emergency when blood supply to part of the brain is cut off.","Critical","Control blood pressure, avoid smoking, exercise regularly","Adults 50+")
add_disease("Dengue Fever",[("Paracetamol","Avoid Aspirin and Ibuprofen"),("IV Fluids","Monitor platelet count")],"Dr. Amal - Infectious Disease Specialist","Infectious Disease",["High fever","Severe joint pain","Skin rash","Bleeding gums"],"A mosquito-borne viral disease in tropical climates.","High","Use mosquito repellent, eliminate standing water","All ages")
add_disease("Psoriasis",[("Methotrexate","Avoid alcohol completely"),("Adalimumab","Monitor for infections")],"Dr. Joud - Dermatologist","Dermatology",["Red scaly patches","Itching","Dry cracked skin","Nail changes"],"A skin disease causing red itchy scaly patches.","Moderate","Moisturize daily, avoid triggers, manage stress","Adults")

def query_disease(disease_name):
    results = {"disease": disease_name, "drugs": [], "doctors": [], "symptoms": [],
               "description": "", "severity": "", "prevention": "", "affected_age": ""}
    sparql = f"""
    PREFIX med: <http://healthcare.org/medical#>
    SELECT ?drugName ?warning ?doctorName ?symptomName ?description ?severity ?prevention ?affectedAge
    WHERE {{
        ?disease med:diseaseName "{disease_name}"^^<http://www.w3.org/2001/XMLSchema#string> .
        OPTIONAL {{ ?disease med:description ?description . }}
        OPTIONAL {{ ?disease med:severity ?severity . }}
        OPTIONAL {{ ?disease med:prevention ?prevention . }}
        OPTIONAL {{ ?disease med:affectedAge ?affectedAge . }}
        OPTIONAL {{ ?disease med:hasDrug ?drug . ?drug med:drugName ?drugName . ?drug med:warning ?warning . }}
        OPTIONAL {{ ?disease med:hasDoctor ?doctor . ?doctor med:doctorName ?doctorName . }}
        OPTIONAL {{ ?disease med:hasSymptom ?symptom . ?symptom med:symptomName ?symptomName . }}
    }}
    """
    qres = g.query(sparql)
    drugs_seen = set()
    doctors_seen = set()
    symptoms_seen = set()
    for row in qres:
        if row.description: results["description"] = str(row.description)
        if row.severity: results["severity"] = str(row.severity)
        if row.prevention: results["prevention"] = str(row.prevention)
        if row.affectedAge: results["affected_age"] = str(row.affectedAge)
        if row.drugName and str(row.drugName) not in drugs_seen:
            drugs_seen.add(str(row.drugName))
            results["drugs"].append({"name": str(row.drugName), "warning": str(row.warning) if row.warning else ""})
        if row.doctorName and str(row.doctorName) not in doctors_seen:
            doctors_seen.add(str(row.doctorName))
            results["doctors"].append(str(row.doctorName))
        if row.symptomName and str(row.symptomName) not in symptoms_seen:
            symptoms_seen.add(str(row.symptomName))
            results["symptoms"].append(str(row.symptomName))
    return results

def get_all_diseases():
    sparql = """
    PREFIX med: <http://healthcare.org/medical#>
    SELECT ?name WHERE {
        ?d a <http://healthcare.org/medical#Disease> .
        ?d med:diseaseName ?name .
    }
    """
    return sorted([str(row.name) for row in g.query(sparql)])

def get_all_symptoms():
    sparql = """
    PREFIX med: <http://healthcare.org/medical#>
    SELECT DISTINCT ?symptomName WHERE {
        ?s a <http://healthcare.org/medical#Symptom> .
        ?s med:symptomName ?symptomName .
    }
    """
    return sorted([str(row.symptomName) for row in g.query(sparql)])

def search_by_symptoms(symptom_list):
    disease_scores = {}
    disease_matches = {}
    all_disease_names = get_all_diseases()
    for disease_name in all_disease_names:
        sparql = f"""
        PREFIX med: <http://healthcare.org/medical#>
        SELECT ?symptomName
        WHERE {{
            ?disease med:diseaseName "{disease_name}"^^<http://www.w3.org/2001/XMLSchema#string> .
            ?disease med:hasSymptom ?symptom .
            ?symptom med:symptomName ?symptomName .
        }}
        """
        qres = g.query(sparql)
        disease_symptoms = [str(row.symptomName).lower() for row in qres]
        total_symptoms = len(disease_symptoms)
        if total_symptoms == 0:
            continue
        matched = []
        for user_sym in symptom_list:
            user_sym_clean = user_sym.strip().lower()
            for dsym in disease_symptoms:
                if user_sym_clean in dsym or dsym in user_sym_clean:
                    matched.append(dsym)
                    break
        if matched:
            score = round((len(matched) / total_symptoms) * 100)
            disease_scores[disease_name] = score
            disease_matches[disease_name] = matched
    results = []
    for disease, score in sorted(disease_scores.items(), key=lambda x: x[1], reverse=True):
        results.append({"disease": disease, "score": score, "matched_symptoms": disease_matches[disease]})
    return results