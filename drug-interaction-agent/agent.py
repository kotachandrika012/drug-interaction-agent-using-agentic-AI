# agent.py

from embedding_utils import load_faiss_db
import openai
import os
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")

# Load FAISS DB
db = load_faiss_db("./faiss_drug_db")

def get_latest_prescription(patient_id):
    import pandas as pd
    df = pd.read_csv("patients.csv")
    patient_data = df[df['patient_id'] == patient_id]
    if not patient_data.empty:
        latest = patient_data.sort_values(by="date_of_purchase", ascending=False).iloc[0]
        return latest['drug_name']
    else:
        return None

def analyze_drug_interaction(old_drug, new_drug):
    query = f"What happens if a patient on {old_drug} starts {new_drug}?"

    docs = db.similarity_search(query, k=4)
    context = "\n\n".join([doc.page_content for doc in docs])

    prompt = f"""
    Based on the following drug information, answer carefully:

    {context}

    Question: {query}

    List possible interactions, side effects, serious warnings, and give a recommendation (Safe / Caution / Dangerous).
    """

    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content
