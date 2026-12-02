import math

import streamlit as st


def calculate_attendance(held: int, attended: int, total: int, minimum: float) -> dict:
    if total < 1:
        raise ValueError("Total pertemuan semester harus lebih dari 0.")
    if held < 0 or held > total:
        raise ValueError("Pertemuan yang sudah berlangsung harus antara 0 dan total semester.")
    if attended < 0 or attended > held:
        raise ValueError("Jumlah hadir harus antara 0 dan pertemuan yang sudah berlangsung.")
    if not 0 <= minimum <= 100:
        raise ValueError("Batas minimum harus antara 0 dan 100 persen.")

    required_attendance = math.ceil(total * minimum / 100)
    remaining = total - held
    still_needed = max(0, required_attendance - attended)
    current_percentage = attended / held * 100 if held else 0.0
    possible = still_needed <= remaining

    return {
        "current_percentage": current_percentage,
        "required_attendance": required_attendance,
        "remaining": remaining,
        "still_needed": still_needed,
        "possible": possible,
        "meets_target": attended >= required_attendance,
    }


st.set_page_config(page_title="Kehadiran Kuliah", page_icon="📊", layout="centered")

st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(145deg, #f3f7f4 0%, #ffffff 58%, #edf5f0 100%); }
    h1 { color: #173d31; font-family: Georgia, serif; }
    [data-testid="stMetricValue"] { color: #176b4a; }
    div.stButton > button[kind="primaryFormSubmit"] {
        background: #176b4a; border-color: #176b4a; color: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Kehadiran Kuliah")
st.caption("Hitung persentase kehadiran dan cek apakah syarat minimum UAS masih dapat dipenuhi.")

with st.form("attendance_form"):
    left, right = st.columns(2)
    with left:
        total = st.number_input("Total pertemuan semester", min_value=1, value=16, step=1)
        held = st.number_input("Pertemuan sudah berlangsung", min_value=0, value=8, step=1)
    with right:
        attended = st.number_input("Jumlah pertemuan yang dihadiri", min_value=0, value=7, step=1)
        minimum = st.number_input("Minimum kehadiran (%)", min_value=0.0, max_value=100.0,
                                  value=75.0, step=1.0)
    submitted = st.form_submit_button("Hitung kelayakan UAS", type="primary", use_container_width=True)

try:
    result = calculate_attendance(int(held), int(attended), int(total), float(minimum))
except ValueError as error:
    st.error(str(error))
else:
    st.divider()
    metric_left, metric_middle, metric_right = st.columns(3)
    metric_left.metric("Persentase saat ini", f"{result['current_percentage']:.1f}%")
    metric_middle.metric("Kehadiran minimum", f"{result['required_attendance']} kali")
    metric_right.metric("Sisa pertemuan", f"{result['remaining']} kali")
    st.progress(min(result["current_percentage"], 100) / 100)

    if result["meets_target"]:
        st.success(
            f"Target minimum sudah terpenuhi. Anda telah hadir {int(attended)} kali; "
            f"minimum untuk UAS adalah {result['required_attendance']} kali."
        )
    elif result["possible"]:
        st.warning(
            f"Masih bisa memenuhi syarat UAS. Anda perlu hadir pada "
            f"{result['still_needed']} dari {result['remaining']} pertemuan tersisa."
        )
    else:
        st.error(
            f"Target minimum tidak lagi dapat dicapai. Anda membutuhkan "
            f"{result['still_needed']} kehadiran, tetapi hanya ada {result['remaining']} pertemuan tersisa. "
            "Silakan konfirmasi aturan kehadiran dengan dosen atau bagian akademik."
        )

    st.caption("Jumlah kehadiran minimum dibulatkan ke atas ke bilangan bulat.")