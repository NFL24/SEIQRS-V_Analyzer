import streamlit as st
import numpy as np
import pandas as pd
import sys
from pathlib import Path

# Tambahkan parent directory ke path untuk import utils
sys.path.append(str(Path(__file__).parent.parent))
from fungsi import (
    seiqrs_v_model, rk4_classical, hitung_r0, get_sensitivity_plot
)

# KONFIGURASI HALAMAN
st.set_page_config(
    page_title="SEIQRS-V Analyzer", 
    layout="wide",
    page_icon="💻"
)

# CSS STYLING
st.markdown("""
<style>
    .stApp { background-color: #0d1117; }
    .main-title {
        font-size: 3rem;
        font-weight: 900;
        color: #ffffff;
        text-shadow: 0px 0px 15px rgba(88, 166, 255, 0.8);
    }
    .subtitle {
        font-size: 1.3rem;
        font-weight: 700;
        color: #e6edf3;
        margin-bottom: 30px;
    }
    .stApp, .stApp label, .stMarkdown, .stText {
        color: #ffffff !important; 
    }
    section[data-testid="stSidebar"] *, 
    section[data-testid="stSidebar"] a,
    section[data-testid="stSidebar"] p {
        color: black !important;
    }
    [data-testid="stDownloadButton"] > button {
        background-color: #36454f !important; 
        color: #0d1117 !important;
    }
    .katex, .katex .base, .katex .strut {
        color: #ffffff !important; 
    }
    .st-emotion-cache-1ftss4l {
        background-color: transparent !important;
    }
</style>
""", unsafe_allow_html=True)

# SIDEBAR
with st.sidebar:
    st.success("""
    **Fitur Halaman Ini:**
    - Analisis parameter β
    - Analisis parameter δ
    - Analisis parameter η
    - Grafik perbandingan
    - Tabel perbandingan
    - Kesimpulan 
    
    """)

# HALAMAN UTAMA
st.markdown('<p class="main-title">Analisis Sensitivitas Parameter</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Pengaruh Variasi Parameter β, δ, dan η terhadap Penyebaran Virus</p>', unsafe_allow_html=True)

st.info("""
 **Berdasarkan Tabel 1 Jurnal:**

Tiga parameter kunci yang mempengaruhi dinamika penyebaran virus:

1. **β (Laju Infeksi):** Mengukur seberapa cepat virus menyebar ke komputer susceptible
   - Semakin tinggi β → Penyebaran semakin cepat
   - Berbanding lurus dengan kecepatan infeksi

2. **δ (Laju Karantina):** Mengukur seberapa cepat komputer terinfeksi dikarantina
   - Semakin tinggi δ → Penyembuhan semakin cepat
   - Berbanding terbalik dengan durasi infeksi

3. **η (Laju Recovery):** Mengukur seberapa cepat komputer terinfeksi sembuh langsung
   - Semakin tinggi η → Recovery semakin cepat
   - Berbanding terbalik dengan durasi infeksi
""")

# PENGATURAN ANALISIS
with st.expander("PENGATURAN ANALISIS", expanded=False):
    # Pilih parameter yang akan dianalisis
    param_choice = st.selectbox(
        "Pilih Parameter untuk Dianalisis:",
        ["β (Laju Infeksi)", "δ (Laju Karantina)", "η (Laju Recovery)"]
    )
    
    col_set1, col_set2 = st.columns(2)
    
    with col_set1:
        if "β" in param_choice:
            st.subheader("🔴 Variasi β (Laju Infeksi)")
            st.caption("Nilai default dari jurnal: 0.05, 0.09, 0.13")
            val1 = st.number_input("Nilai β #1", value=0.05, format="%.3f", key="beta1")
            val2 = st.number_input("Nilai β #2", value=0.09, format="%.3f", key="beta2")
            val3 = st.number_input("Nilai β #3", value=0.13, format="%.3f", key="beta3")
            param_values = [val1, val2, val3]
            param_key = 'β'
            param_index = 1
        elif "δ" in param_choice:
            st.subheader("🟡 Variasi δ (Laju Karantina)")
            st.caption("Nilai default dari jurnal: 0.2, 0.3, 0.4")
            val1 = st.number_input("Nilai δ #1", value=0.2, format="%.3f", key="delta1")
            val2 = st.number_input("Nilai δ #2", value=0.3, format="%.3f", key="delta2")
            val3 = st.number_input("Nilai δ #3", value=0.4, format="%.3f", key="delta3")
            param_values = [val1, val2, val3]
            param_key = 'δ'
            param_index = 8
        elif "η" in param_choice:
            st.subheader("🟢 Variasi η (Laju Recovery)")
            st.caption("Nilai default dari jurnal: 0.2, 0.35, 0.5")
            val1 = st.number_input("Nilai η #1", value=0.2, format="%.3f", key="eta1")
            val2 = st.number_input("Nilai η #2", value=0.35, format="%.3f", key="eta2")
            val3 = st.number_input("Nilai η #3", value=0.5, format="%.3f", key="eta3")
            param_values = [val1, val2, val3]
            param_key = 'η'
            param_index = 9
    
    with col_set2:
        st.subheader("Parameter Tetap (Fixed)")
        st.caption("Sesuai dengan simulasi jurnal")
        
        A_fixed = st.number_input("A (Laju Masuk)", value=0.01, format="%.3f", key="A_sens")
        epsilon_fixed = st.number_input("ε (Q ke R)", value=0.65, format="%.3f", key="eps_sens")
        mu_fixed = st.number_input("μ (Kerusakan Natural)", value=0.0, format="%.3f", key="mu_sens")
        gamma_fixed = st.number_input("γ (E ke I)", value=0.45, format="%.3f", key="gamma_sens")
        alpha_fixed = st.number_input("α (Kerusakan Virus)", value=0.0, format="%.3f", key="alpha_sens")
        theta_fixed = st.number_input("θ (R ke S)", value=0.01, format="%.3f", key="theta_sens")
        chi_fixed = st.number_input("χ (V ke S)", value=0.55, format="%.3f", key="chi_sens")
        rho_fixed = st.number_input("ρ (Vaksinasi)", value=0.65, format="%.3f", key="rho_sens")
        
        st.subheader("Kondisi Awal")
        st.caption("Sesuai simulasi 3 jurnal: S₀=75, E₀=25")
        S0_sens = st.number_input("S₀ (Susceptible)", value=75.0, key="S0_sens")
        E0_sens = st.number_input("E₀ (Exposed)", value=25.0, key="E0_sens")
        
        t_max_sens = st.slider("Durasi Simulasi (Hari)", 10, 200, 100, key="t_sens")

# TOMBOL JALANKAN ANALISIS
if st.button("JALANKAN", type="primary", use_container_width=True):
    with st.spinner("🔄 Menghitung untuk semua variasi parameter..."):
        # Set parameter dasar
        base_params = [A_fixed, 0.09, mu_fixed, rho_fixed, theta_fixed, chi_fixed, 
                      gamma_fixed, alpha_fixed, 0.3, 0.35, epsilon_fixed]
        
        y0_sens = np.array([S0_sens, E0_sens, 0.0, 0.0, 0.0, 0.0])
        
        all_results = []
        all_r0 = []
        
        for val in param_values:
            params_temp = base_params.copy()
            params_temp[param_index] = val
            
            t_result, y_result = rk4_classical(seiqrs_v_model, y0_sens, (0, t_max_sens), 0.1, params_temp)
            r0_temp = hitung_r0(params_temp)
            
            all_results.append((t_result, y_result))
            all_r0.append(r0_temp)
    
    st.success("✅ Analisis selesai!")
    

    # TAMPILKAN HASIL R0

    st.markdown("---")
    st.subheader(f"Nilai R₀ untuk Berbagai {param_choice}")
    
    cols_r0 = st.columns(len(param_values))
    for idx, (val, r0_val) in enumerate(zip(param_values, all_r0)):
        with cols_r0[idx]:
            status = "✅ Bebas" if r0_val < 1 else "⚠️ Endemik"
            cols_r0[idx].metric(
                f"{param_key} = {val:.3f}",
                f"R₀ = {r0_val:.4f}",
                status
            )
    

    # PLOT GRAFIK SENSITIVITAS

    st.markdown("---")
    st.subheader(f"Grafik Sensitivitas Parameter {param_choice}")
    st.pyplot(get_sensitivity_plot(param_key, param_values, all_results))
    

    # ANALISIS KESIMPULAN

    st.markdown("---")
    st.subheader("Kesimpulan Analisis")
    
    if param_key == 'β':
        st.write(f"""
        ### Pengaruh Parameter β (Laju Infeksi)
        
        **Hasil Observasi:**
        
        Dari grafik di atas dapat disimpulkan:
        
        **Hubungan dengan Exposed (E):**
        - Semakin **tinggi** nilai β ({param_values[0]:.3f} → {param_values[2]:.3f})
        - Jumlah komputer pada kelompok **Exposed** semakin tinggi
        - Peak infeksi terjadi lebih cepat
        
        **Hubungan dengan Infectious (I):**
        - Semakin tinggi β, jumlah komputer **Infectious** meningkat
        - Durasi infeksi lebih panjang
        - Penyebaran virus lebih masif
        
        **Nilai R₀:**
        - R₀ meningkat: {all_r0[0]:.4f} → {all_r0[2]:.4f}
        - Hubungan: β **berbanding lurus** dengan R₀
        
        **Kesimpulan Utama:**
        > Parameter β **berbanding lurus** dengan kecepatan penyebaran virus. 
        > Semakin tinggi β, semakin cepat dan masif penyebaran virus dalam jaringan.
        
        **Rekomendasi Praktis:**
        1. **Isolasi Jaringan:** Kurangi kontak antar komputer untuk menurunkan β
        2. **Segmentasi Network:** Bagi jaringan menjadi sub-network yang terisolasi
        3. **Firewall & Access Control:** Batasi komunikasi yang tidak perlu
        4. **Network Monitoring:** Deteksi dini kontak yang mencurigakan
        """)
        
    elif param_key == 'δ':
        st.write(f"""
        ### Pengaruh Parameter δ (Laju Karantina)
        
        **Hasil Observasi:**
        
        Dari grafik di atas dapat disimpulkan:
        
        ✅ **Hubungan dengan Infectious (I):**
        - Semakin **tinggi** nilai δ ({param_values[0]:.3f} → {param_values[2]:.3f})
        - Jumlah komputer pada kelompok **Infectious** semakin rendah
        - Peak infeksi berkurang signifikan
        
        ✅ **Hubungan dengan Quarantined (Q):**
        - Semakin tinggi δ, lebih banyak komputer masuk karantina
        - Komputer terinfeksi lebih cepat diisolasi
        - Penyebaran ke komputer lain berkurang
        
        ✅ **Efektivitas Karantina:**
        - Durasi waktu sebagai Infectious berkurang
        - Virus lebih cepat terkendali
        - Jumlah total terinfeksi menurun
        
        **Kesimpulan Utama:**
        > Parameter δ **berbanding terbalik** dengan kecepatan penyebaran virus.
        > Semakin tinggi δ, semakin cepat virus dapat dikendalikan melalui karantina.
        
        **Rekomendasi Praktis:**
        1. **Automated Quarantine:** Sistem otomatis untuk mengisolasi komputer terinfeksi
        2. **Fast Response Time:** Kurangi waktu dari deteksi hingga karantina
        3. **VLAN Separation:** Pindahkan komputer terinfeksi ke VLAN terpisah
        4. **Network Access Control (NAC):** Otomatis blok akses komputer terinfeksi
        """)
        
    else:  # η
        st.write(f"""
        ### Pengaruh Parameter η (Laju Recovery)
        
        **Hasil Observasi:**
        
        Dari grafik di atas dapat disimpulkan:
        
        ✅ **Hubungan dengan Infectious (I):**
        - Semakin **tinggi** nilai η ({param_values[0]:.3f} → {param_values[2]:.3f})
        - Jumlah komputer pada kelompok **Infectious** semakin rendah
        - Durasi infeksi berkurang
        
        ✅ **Hubungan dengan Recovered (R):**
        - Semakin tinggi η, lebih banyak komputer langsung sembuh
        - Tidak perlu melalui karantina (Q)
        - Recovery lebih efisien
        
        ✅ **Efektivitas Recovery:**
        - Komputer terinfeksi lebih cepat pulih
        - Mengurangi beban sistem karantina
        - Total waktu gangguan menurun
        
        **Kesimpulan Utama:**
        > Parameter η **berbanding terbalik** dengan durasi infeksi.
        > Semakin tinggi η, semakin cepat komputer terinfeksi dapat pulih dan kembali normal.
        
        **Rekomendasi Praktis:**
        1. **Update Anti-Virus:** Pastikan definisi virus selalu terbaru
        2. **Automated Cleaning:** Sistem pembersihan otomatis saat terdeteksi virus
        3. **System Restore Points:** Backup rutin untuk recovery cepat
        4. **Patch Management:** Update security patch secara teratur
        5. **Incident Response Plan:** Prosedur recovery yang terstandar dan cepat
        """)
    

    # TABEL PERBANDINGAN

    st.markdown("---")
    st.subheader("Perbandingan Kondisi Akhir")
    
    comparison_data = []
    for idx, (val, (t_res, y_res), r0_val) in enumerate(zip(param_values, all_results, all_r0)):
        final = y_res[-1]
        comparison_data.append({
            f'{param_key}': val,
            'R₀': f"{r0_val:.4f}",
            'S_final': f"{final[0]:.2f}",
            'E_final': f"{final[1]:.2f}",
            'I_final': f"{final[2]:.2f}",
            'Q_final': f"{final[3]:.2f}",
            'R_final': f"{final[4]:.2f}",
            'V_final': f"{final[5]:.2f}",
            'Total': f"{np.sum(final):.2f}"
        })
    
    df_comparison = pd.DataFrame(comparison_data)
    st.dataframe(df_comparison, use_container_width=True, hide_index=True)
    

    # EXPORT HASIL

    st.markdown("---")
    st.subheader("📥 Export Hasil Analisis")
    
    csv_comparison = df_comparison.to_csv(index=False)
    st.download_button(
        label="Download Tabel Perbandingan (CSV)",
        data=csv_comparison,
        file_name=f"sensitivity_analysis_{param_key}_{param_values[0]:.3f}_{param_values[2]:.3f}.csv",
        mime="text/csv"
    )
    
    st.success("✅ Analisis sensitivitas selesai! Anda dapat download hasil di atas.")