import streamlit as st
import hashlib
from pathlib import Path
import os

def calculate_sha256(file_path):
    """Calculate SHA-256 hash of a file."""
    hash_func = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_func.update(chunk)
    return hash_func.hexdigest()

# Page configuration - must be the first Streamlit command
st.set_page_config(
    page_title="Forensics Lab 1: Hashing Verification",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .success-message { color: #28a745; font-weight: bold; }
    .error-message { color: #dc3545; font-weight: bold; }
    .hint-box {
        background-color: #e9f7ff;
        border-left: 4px solid #0066cc;
        padding: 1rem;
        margin: 2rem 0;
        border-radius: 4px;
    }
    .lab-header { text-align: center; margin-bottom: 2rem; }
</style>
""", unsafe_allow_html=True)

# Initialize session state variables
if 'step' not in st.session_state:
    st.session_state.step = 1
    st.session_state.attempts = 0
    st.session_state.max_attempts = 3
    st.session_state.completed = False
    st.session_state.evidence_hash = None
    st.session_state.verification_tried = False

# Lab title and header
st.markdown("""
<div class="lab-header">
    <h1>:mag: Forensics Lab 1: Hashing Verification</h1>
    <p><b>Microlearning Objective:</b> Understand cryptographic hashing for evidence integrity verification</p>
    <div style="background-color: #f8f9fa; padding: 0.5rem; border-radius: 4px;">
        Estimated Time: 12-18 minutes
    </div>
</div>
""", unsafe_allow_html=True)

# Progress indicator
st.progress(st.session_state.step / 3)
st.caption(f"Step {st.session_state.step}/3 • Evidence Verification Process")

# Lab Steps
if st.session_state.step == 1:
    # Introduction and learning objectives
    st.subheader("Step 1: Understanding Hash Functions")
    
    st.markdown("""
    **Why hashing matters in digital forensics:**
    
    In forensic investigations, maintaining evidence integrity is crucial. Cryptographic hash functions like SHA-256 ensure that:
    - Data hasn't been altered
    - Files can be uniquely identified
    - Chain of custody remains intact
    
    A small change in a file produces a completely different hash value due to the avalanche effect.
    """)

    # Interactive demonstration
    st.markdown("---")
    st.subheader("Try it Yourself: Hash Generation")
    user_text = st.text_input(
        "Enter any text to generate its SHA-256 hash:", 
        placeholder="Type something here..."
    )
    
    if user_text:
        generated_hash = hashlib.sha256(user_text.encode('utf-8')).hexdigest()
        st.code(generated_hash, language="text")
        st.caption("This is the SHA-256 hash of your input text.")

    # Next button
    if st.button("Next", type="primary"):
        st.session_state.step = 2
        st.rerun()

elif st.session_state.step == 2:
    # Evidence upload and verification setup
    st.subheader("Step 2: Verify Evidence Integrity")
    
    st.markdown("""
    <div class="hint-box">
    <b>Scenario:</b> You've received a disk image from a crime scene. Before analysis, you must verify its integrity by comparing hash values.
    </div>
    """, unsafe_allow_html=True)

    # File uploader for evidence
    st.markdown("---")
    uploaded_file = st.file_uploader(
        "Upload the evidence file (suspect_image.E01)", 
        type=["E01", "dd", "raw"],
        help="Download the evidence package from your course materials"
    )

    if uploaded_file:
        # Save uploaded file temporarily
        temp_path = Path("temp_evidence.E01")
        with open(temp_path, 'wb') as f:
            f.write(uploaded_file.getvalue())
        
        st.success(f"Evidence uploaded successfully! File size: {os.path.getsize(temp_path)} bytes")
        st.session_state.evidence_hash = calculate_sha256(temp_path)
        
        # Show calculated hash
        st.code(st.session_state.evidence_hash)
        st.caption("This is the SHA-256 hash of your uploaded evidence file.")

    # Next button (enabled only if evidence was uploaded)
    if uploaded_file and not st.session_state.verification_tried:
        if st.button("Proceed to Verification", type="primary"):
            st.session_state.step = 3
            st.rerun()
    else:
        st.info("Please upload the evidence file before proceeding.")

elif st.session_state.step == 3:
    # Hash verification and conclusion
    st.subheader("Step 3: Verify Against Known Hash")
    
    if not st.session_state.evidence_hash:
        st.warning("No evidence hash available. Please restart the lab.")
        if st.button("Restart Lab", type="secondary"):
            st.session_state.clear()
            st.rerun()
        st.stop()

    # Verification input
    expected_hash = st.text_input(
        "Enter the expected SHA-256 hash value from your course materials:",
        placeholder="e.g. a3b1c2d3e4f5a6b7..."
    )
    
    if st.button("Verify Hash", type="primary"):
        st.session_state.attempts += 1
        st.session_state.verification_tried = True
        expected_hash_clean = expected_hash.strip().lower()

        # Check if hash matches
        if expected_hash_clean == st.session_state.evidence_hash.lower():
            st.success("✅ CORRECT! The evidence integrity has been verified.")
            st.balloons()  # Celebration effect
            st.markdown("""
            **Conclusion:** You've successfully verified that the disk image matches 
            the expected hash value. This confirms:
            - No tampering occurred during transfer
            - The evidence is authentic
            - Chain of custody remains intact
            """)
            
            st.session_state.completed = True
        else:
            if st.session_state.attempts >= st.session_state.max_attempts:
                st.error("❌ INCORRECT. You've exceeded the maximum attempts.")
                st.info(f"The correct hash is: {st.session_state.evidence_hash}")
            else:
                st.warning(f"❌ Incorrect hash. ({st.session_state.attempts}/{st.session_state.max_attempts})")

        st.markdown("---")
        st.success("Lab Complete! You've successfully demonstrated evidence verification.")
        
        if st.button("Return to Main Menu", type="secondary"):
            st.session_state.clear()
            st.rerun()

# Footer with educational disclaimer
    st.markdown("---")
    st.caption("""
*Note: This is a simulated environment for educational purposes only. 
Real digital forensics requires proper authorization and legal authority.*
""")