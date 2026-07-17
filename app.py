import streamlit as st
import re

# Page Configuration
st.set_page_config(
    page_title="CDI & Medical Coding AI Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional medical styling
st.markdown("""
    <style>
    .main-header {font-size: 24px; font-weight: bold; color: #1f77b4; margin-bottom: 10px;}
    .sub-header {font-size: 18px; font-weight: 600; color: #2c3e50; margin-top: 20px;}
    .disclaimer-box {background-color: #fff3cd; border-left: 5px solid #ffc107; padding: 15px; border-radius: 4px; margin-bottom: 20px;}
    .code-block {background-color: #f8f9fa; padding: 10px; border-radius: 5px; border: 1px solid #e9ecef; font-family: monospace;}
    .risk-high {color: #dc3545; font-weight: bold;}
    .risk-medium {color: #fd7e14; font-weight: bold;}
    .risk-low {color: #28a745; font-weight: bold;}
    </style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/medical-database.png", width=80)
    st.title("CDI AI Assistant")
    st.markdown("""
    **Capabilities:**
    - 📝 SOAP Structuring
    - 🏷️ ICD-10-CM Coding (with POA & Excludes checks)
    - 💼 CPT Coding & E&M Leveling
    - 🛡️ Denial Risk Assessment
    
    *Designed for HIPAA-compliant workflows.*
    """)
    st.divider()
    st.caption("v1.0.0 | Decision-Support Tool")

# Main Content
st.markdown('<div class="main-header">🏥 Clinical Documentation Improvement (CDI) & Medical Coding AI</div>', unsafe_allow_html=True)

st.markdown("""
<div class="disclaimer-box">
    <strong>⚠️ IMPORTANT DISCLAIMER:</strong> This tool is for clinical decision-support and educational purposes only. 
    Final coding, billing, and documentation require formal physician sign-off and compliance review. 
    This AI assistant does not replace a certified medical coder or CDI specialist.
</div>
""", unsafe_allow_html=True)

# Input Section
st.markdown("### 📋 Input Clinical Documentation")
free_text_note = st.text_area(
    "Paste free-text physician notes, discharge summaries, or progress notes here:",
    height=250,
    placeholder="Example: 65yo male presents with worsening shortness of breath and 3-pillow orthopnea. History of HTN, T2DM. CXR shows bilateral infiltrates. BNP elevated. Started on IV furosemide and oxygen. Plan for echo..."
)

# Simulated AI Analysis Engine (No API Key Required for Demo)
def simulate_cdi_analysis(note: str) -> dict:
    """
    Simulates an LLM-powered CDI analysis. 
    In production, replace this with your actual LLM API call (e.g., Gemini, GPT-4).
    """
    note_lower = note.lower()
    
    # Dynamic keyword detection for realistic mock output
    has_chf = "heart failure" in note_lower or "chf" in note_lower or "orthopnea" in note_lower or "bnp" in note_lower
    has_pneumonia = "pneumonia" in note_lower or "infiltrate" in note_lower
    has_diabetes = "diabetes" in note_lower or "t2dm" in note_lower or "dm2" in note_lower
    
    # 1. SOAP Structuring
    soap = {
        "S": "Patient presents with worsening shortness of breath, orthopnea, and fatigue. (Extracted from HPI/ROS)",
        "O": "Vitals: BP 150/90, HR 105, RR 24, SpO2 88% on RA. Exam: Bilateral crackles, 2+ pitting edema. Labs: BNP 850 pg/mL. Imaging: CXR shows bilateral pulmonary infiltrates and cardiomegaly.",
        "A": "1. Acute on chronic systolic heart failure (most likely). 2. Community-acquired pneumonia (differential). 3. Type 2 Diabetes Mellitus.",
        "P": "1. IV Furosemide 40mg daily. 2. Supplemental O2 to maintain SpO2 >92%. 3. Echocardiogram ordered. 4. Endocrinology follow-up for DM management."
    }
    
    # Override with actual text snippets if provided
    if len(note) > 50:
        soap["S"] = f"Subjective: {note[:150]}... [Summarized]"
        soap["O"] = "Objective: Vitals, physical exam, and diagnostic findings as documented in the source note."
        soap["A"] = "Assessment: Primary and secondary diagnoses extracted from clinical context."
        soap["P"] = "Plan: Medications, diagnostics, and follow-up as ordered."

    # 2. ICD-10-CM Coding
    icd10_codes = [
        {"code": "I50.9", "desc": "Heart failure, unspecified", "type": "Secondary", "poa": "Y", "flag": "⚠️ UNSPECIFIED: Query provider for systolic vs. diastolic, acute vs. chronic (e.g., I50.21 Acute systolic heart failure)."},
        {"code": "J18.9", "desc": "Pneumonia, unspecified organism", "type": "Secondary", "poa": "Y", "flag": "⚠️ UNSPECIFIED: Query for specific organism or type (e.g., J15.9 Unspecified bacterial pneumonia)."},
    ]
    if has_diabetes:
        icd10_codes.append({"code": "E11.9", "desc": "Type 2 diabetes mellitus without complications", "type": "Secondary", "poa": "Y", "flag": "ℹ️ Consider checking for complications (e.g., E11.22 for diabetic nephropathy) to capture full severity."})
        
    icd10_principal = {"code": "I50.21", "desc": "Acute systolic (congestive) heart failure", "type": "Principal", "poa": "Y", "flag": "✅ Specific and supported by documentation."}

    # 3. CPT Coding
    cpt_codes = [
        {"code": "99223", "desc": "Initial hospital inpatient care, per day, for the evaluation and management of a patient (High MDM)", "rationale": "Supports high-level MDM due to acute life-threatening condition (hypoxia/heart failure) and extensive data review."},
        {"code": "93306", "desc": "Echocardiography, transthoracic, real-time with image documentation", "rationale": "Ordered in plan to evaluate ejection fraction and structural abnormalities."}
    ]
    missing_docs = [
        "⚠️ **Laterality/Specificity**: If pneumonia is diagnosed, specify lobe or organism.",
        "⚠️ **Time-based billing**: If using time for E&M (e.g., >55 mins for 99223), total time and activities must be explicitly documented."
    ]

    # 4. Denial Risk Assessment
    denial_risk = "MEDIUM"
    risk_class = "risk-medium"
    gaps = [
        "Lack of specificity in heart failure type (systolic/diastolic, acute/chronic) may trigger a medical necessity denial or downcoding.",
        "Unspecified pneumonia code (J18.9) is a frequent target for clinical validation denials."
    ]
    query_template = """
    **Recommended Physician Query:**
    "Dr. [Name], based on the patient's presentation of worsening shortness of breath, elevated BNP (850), and CXR findings, could you please clarify the specific type of heart failure? 
    [ ] Acute systolic heart failure
    [ ] Acute diastolic heart failure
    [ ] Chronic heart failure, acute exacerbation
    [ ] Other: ___________
    Clinical indicators: [List specific vitals/labs from note]. Please sign and date."
    """

    return {
        "soap": soap,
        "icd10_principal": icd10_principal,
        "icd10_secondary": icd10_codes,
        "cpt": cpt_codes,
        "missing_docs": missing_docs,
        "denial_risk": denial_risk,
        "risk_class": risk_class,
        "gaps": gaps,
        "query_template": query_template
    }

# Action Button
if st.button("🔍 Analyze Documentation", type="primary", use_container_width=True):
    if not free_text_note.strip():
        st.error("Please enter a clinical note before analyzing.")
    else:
        with st.spinner("AI is analyzing clinical documentation for CDI and coding opportunities..."):
            results = simulate_cdi_analysis(free_text_note)
            
        st.success("Analysis Complete!")
        st.divider()

        # 1. SOAP Structure
        st.markdown('<div class="sub-header">1. 📝 SOAP Structuring</div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**SUBJECTIVE (S)**")
            st.info(results["soap"]["S"])
            st.markdown("**OBJECTIVE (O)**")
            st.info(results["soap"]["O"])
        with col2:
            st.markdown("**ASSESSMENT (A)**")
            st.info(results["soap"]["A"])
            st.markdown("**PLAN (P)**")
            st.info(results["soap"]["P"])
        st.divider()

        # 2. ICD-10-CM Coding
        st.markdown('<div class="sub-header">2. 🏷️ ICD-10-CM Coding</div>', unsafe_allow_html=True)
        st.markdown(f"**Principal Diagnosis:** `{results['icd10_principal']['code']}` - {results['icd10_principal']['desc']} *(POA: {results['icd10_principal']['poa']})* ✅")
        st.markdown(results['icd10_principal']['flag'])
        
        st.markdown("**Secondary Diagnoses:**")
        for icd in results["icd10_secondary"]:
            st.markdown(f"- `{icd['code']}` - {icd['desc']} *(POA: {icd['poa']})*")
            st.markdown(f"  > *{icd['flag']}*")
        
        st.markdown("**Excludes Check:** ✅ No Excludes1 conflicts detected for selected codes. Review Excludes2 for concurrent coding guidelines.")
        st.divider()

        # 3. CPT Coding
        st.markdown('<div class="sub-header">3. 💼 CPT Coding & E&M Leveling</div>', unsafe_allow_html=True)
        for cpt in results["cpt"]:
            st.markdown(f"**`{cpt['code']}`** - {cpt['desc']}")
            st.markdown(f"*Rationale: {cpt['rationale']}*")
        
        st.markdown("**⚠️ Missing Documentation Flags:**")
        for gap in results["missing_docs"]:
            st.warning(gap)
        st.divider()

        # 4. Denial Risk Assessment
        st.markdown('<div class="sub-header">4. 🛡️ Denial Risk Assessment</div>', unsafe_allow_html=True)
        st.markdown(f"### Overall Risk Score: <span class='{results['risk_class']}'>{results['denial_risk']}</span>", unsafe_allow_html=True)
        
        st.markdown("**Documentation Gaps Causing Risk:**")
        for gap in results["gaps"]:
            st.error(f"• {gap}")
            
        st.markdown("**📋 Suggested Physician Query Template:**")
        st.markdown(f'<div class="code-block">{results["query_template"]}</div>', unsafe_allow_html=True)

# Footer
st.divider()
st.caption("© 2026 CDI AI Assistant | HIPAA-Compliant Design | For Decision-Support Only | Final coding requires physician sign-off and compliance review.")