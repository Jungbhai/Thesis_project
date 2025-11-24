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

st.sidebar.markdown("Upload all required files before running the simulation.")

csv_file = st.sidebar.file_uploader(
    "Transportation CSV",
    type=["csv"],
    help="Upload transportation.csv or any CSV with the same structure."
)

osm_file = st.sidebar.file_uploader(
    "OSM Map (map.osm)",
    type=["osm", "xml"],
    help="OpenStreetMap extract of your intersection."
)

typemap_file = st.sidebar.file_uploader(
    "Typemap XML (typemap.xml)",
    type=["xml"],
    help="Typemap for polyconvert (e.g., building, water, landuse)."
)

sumocfg_file = st.sidebar.file_uploader(
    "SUMO Config (map.sumo.cfg)",
    type=["cfg", "sumocfg", "xml"],
    help="SUMO configuration file referencing map.net.xml, map.rou.xml, etc."
)

st.sidebar.markdown("---")
st.sidebar.markdown("All files will be saved with fixed names so that `run_sumo_from_csv.py` can use them automatically.")


# ========= MAIN LAYOUT =========

st.title("Traffic Simulation Runner (SUMO + Streamlit)")

st.write(
    """
This app lets you upload your SUMO configuration files and traffic CSV, 
then runs your existing **run_sumo_from_csv.py** script to build the network, 
generate routes, and launch **SUMO-GUI**.
"""
)

st.markdown("### Steps")
st.markdown(
    """
1. Upload **all files** in the sidebar.  
2. Click **Submit & Run Simulation** below.  
3. SUMO-GUI will open on your machine (check the terminal where you ran Streamlit).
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
    if typemap_file is None:
        missing.append("Typemap XML (typemap.xml)")
    if sumocfg_file is None:
        missing.append("SUMO Config (map.sumo.cfg)")

    if missing:
        st.error("Please upload the following file(s): " + ", ".join(missing))
    else:
        with st.spinner("Saving files and starting simulation..."):
            # 2) Save all files with the expected names
            ok_csv = save_uploaded_file(csv_file, "transportation.csv")
            ok_osm = save_uploaded_file(osm_file, "map.osm")
            ok_type = save_uploaded_file(typemap_file, "typemap.xml")
            ok_cfg = save_uploaded_file(sumocfg_file, "map.sumo.cfg")

            if not (ok_csv and ok_osm and ok_type and ok_cfg):
                st.error("Failed to save one or more files. Please try again.")
            else:
                try:
                    # 3) Call your existing script's main() function
                    run_sumo_from_csv.main()
                    st.success("Simulation launched! Check the SUMO-GUI window.")
                except Exception as e:
                    st.error(f"Error while running simulation: {e}")
