import streamlit as st
import os
import io

# We assume run_sumo_from_csv.py is in the same folder
import run_sumo_from_csv


# ========= HELPER TO SAVE UPLOADED FILES =========

def save_uploaded_file(uploaded_file, target_name):
    """
    Save an UploadedFile object to disk with a given filename.
    Overwrites if it already exists.
    """
    if uploaded_file is None:
        return False

    with open(target_name, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return True


# ========= SIDEBAR: FILE UPLOADS =========

st.sidebar.title("Simulation File Upload")

st.sidebar.markdown("Upload only the required files below.")

csv_file = st.sidebar.file_uploader(
    "Transportation CSV",
    type=["csv"],
    help="Upload transportation.csv or similar."
)

osm_file = st.sidebar.file_uploader(
    "OSM Map (map.osm)",
    type=["osm", "xml"],
    help="Upload your OSM file for the intersection."
)

st.sidebar.markdown("---")
st.sidebar.markdown("Note: `typemap.xml` and `map.sumo.cfg` are automatically loaded from the local folder.")


# ========= MAIN LAYOUT =========

st.title("Traffic Simulation Runner (SUMO + Streamlit)")

st.write(
    """
This app lets you upload your SUMO OSM map and traffic CSV, 
then runs your existing **run_sumo_from_csv.py** script 
to build the network, generate routes, and launch **SUMO-GUI**.
"""
)

st.markdown("### Steps")
st.markdown(
    """
1. Upload:  
   - **transportation.csv**  
   - **map.osm**  
2. `typemap.xml` and `map.sumo.cfg` will be automatically loaded from the project folder.  
3. Click **Submit & Run Simulation** to launch SUMO.
"""
)

# Button in main area
if st.button("Submit & Run Simulation"):
    # 1) Validate uploads
    missing = []
    if csv_file is None:
        missing.append("Transportation CSV")
    if osm_file is None:
        missing.append("OSM Map (map.osm)")

    if missing:
        st.error("Please upload: " + ", ".join(missing))
    else:
        with st.spinner("Saving files and starting simulation..."):

            # ---- Save uploaded files ----
            save_uploaded_file(csv_file, "transportation.csv")
            save_uploaded_file(osm_file, "map.osm")

            # ---- Check local required files ----
            if not os.path.exists("typemap.xml"):
                st.error("Missing required file: typemap.xml (must be in project folder).")
            elif not os.path.exists("map.sumo.cfg"):
                st.error("Missing required file: map.sumo.cfg (must be in project folder).")
            else:
                try:
                    # Call your SUMO runner
                    run_sumo_from_csv.main()
                    st.success("Simulation launched! Check SUMO-GUI window.")
                except Exception as e:
                    st.error(f"Error while running simulation: {e}")
