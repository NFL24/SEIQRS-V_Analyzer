import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Tambahkan parent directory ke path untuk import utils
sys.path.append(str(Path(__file__).parent.parent))
from fungsi import (
    hitung_r0,
    hitung_titik_ekuilibrium_bebas_virus,
    hitung_titik_ekuilibrium_endemik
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
    .stApp { background-color: #0d1114; }
    .main-title {
        font-size: 3rem;
        font-weight: 600;
        color: #ffffff;
        text-shadow: 0px 0px 15px rgba(5, 166, 255, 0.5);
    }
    .subtitle {
        font-size: 1.3rem;
        font-weight: 400;
        color: #e6edf3;
        margin-bottom: 30px;
    }
    .stApp, .stApp label, .stMarkdown, .stText, .stDataFrame, .stTable {
        color: #ffffff !important; 
    }
    .stexpander {
        color: #050505 !important; 
    }
    h1, h2, h3, h4, h5, h6, p, div {
        color: #ffffff !important;
    }
    [data-testid="stCaption"] {
        color: #f0f0f0 !important;
    }
    section[data-testid="stSidebar"] *, 
    section[data-testid="stSidebar"] a,
    section[data-testid="stSidebar"] p {
        color: black !important;
    }
    .stDataFrame td, .stDataFrame th, 
    .stTable td, .stTable th,
    [data-testid="stTable"] p {
        color: #ffffff !important;
        background-color: #161b22 !important; /* Latar belakang sel */
    }
    .stDataFrame th {
        color: #00ff6 !important; /* Warna header tabel */
    }
    pre {
        background-color: #1e1e1e !important; 
    }
    code {
        color: #ffffff !important; 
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
    - Titik ekuilibrium bebas virus
    - Titik ekuilibrium endemik
    - Perhitungan R₀
    - Interpretasi matematis
    
    **Berdasarkan:**
    - Persamaan 4 (Bebas Virus)
    - Persamaan 5 (Endemik)
    - Dari jurnal referensi
    """)

# HALAMAN UTAMA
st.markdown('<p class="main-title">Analisis Titik Ekuilibrium</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Berdasarkan Persamaan 4 & 5 dari Jurnal</p>', unsafe_allow_html=True)

st.info("""
**Tentang Titik Ekuilibrium/Keseimbangan:**

**Titik Ekuilibrium** adalah kondisi di mana sistem mencapai keadaan stabil (tidak berubah terhadap waktu).

- **🟢 Bebas Virus (Disease-Free Equilibrium):** Tidak ada virus dalam jaringan (E=0, I=0)
- **🔴 Endemik (Endemic Equilibrium):** Virus tetap ada dalam jaringan pada tingkat konstan (E≠0, I≠0)
""")

# PANEL PARAMETER
with st.expander("PANEL PARAMETER", expanded=False):
    c1, c2, c3 = st.columns(3)
    
    beta = c1.number_input("β (Laju Infeksi)", value=0.060, format="%.3f", key="eq_beta")
    gamma = c1.number_input("γ (E ke I)", value=0.450, format="%.3f", key="eq_gamma")
    delta = c1.number_input("δ (I ke Q)", value=0.300, format="%.3f", key="eq_delta")
    
    eta = c2.number_input("η (I ke R)", value=0.350, format="%.3f", key="eq_eta")
    epsilon = c2.number_input("ε (Q ke R)", value=0.650, format="%.3f", key="eq_epsilon")
    rho = c2.number_input("ρ (Vaksinasi)", value=0.650, format="%.3f", key="eq_rho")
    
    A = c3.number_input("A (Laju Masuk)", value=0.010, format="%.3f", key="eq_A")
    mu = c3.number_input("μ (Kerusakan Natural)", value=0.0, format="%.3f", key="eq_mu")
    alpha = c3.number_input("α (Kerusakan Virus)", value=0.035, format="%.3f", key="eq_alpha")
    
    theta = c1.number_input("θ (R ke S)", value=0.5, format="%.3f", key="eq_theta")
    chi = c2.number_input("χ (V ke S)", value=0.55, format="%.3f", key="eq_chi")

# TOMBOL HITUNG
if st.button("HITUNG", type="primary", use_container_width=True):
    params = [A, beta, mu, rho, theta, chi, gamma, alpha, delta, eta, epsilon]
    r0 = hitung_r0(params)
    
    st.markdown("---")
    

    # DISPLAY R0
    col_r0_1, col_r0_2, col_r0_3 = st.columns(3)
    col_r0_1.metric("Reproduction Number (R₀)", f"{r0:.6f}")
    col_r0_2.metric("Threshold", "1.0")
    
    if r0 < 1:
        col_r0_3.success("✅ R₀ < 1: Virus akan punah")
    elif r0 == 1:
        col_r0_3.warning("⚖️ R₀ = 1: Kondisi kritis")
    else:
        col_r0_3.error("⚠️ R₀ > 1: Virus akan endemik")
    
    st.markdown("---")
    

    # HITUNG TITIK EKUILIBRIUM
    col_eq1, col_eq2 = st.columns(2)
    
    with col_eq1:
        st.subheader("🟢 Titik Ekuilibrium Bebas Virus")
        st.caption("Kondisi: E = 0, I = 0 (Tidak ada virus)")
        
        eq_virus_free = hitung_titik_ekuilibrium_bebas_virus(params)
        
        df_free = pd.DataFrame({
            'Kompartemen': ['S', 'E', 'I', 'Q', 'R', 'V', 'Total'],
            'Nilai': [
                f"{eq_virus_free['S']:.4f}",
                f"{eq_virus_free['E']:.4f}",
                f"{eq_virus_free['I']:.4f}",
                f"{eq_virus_free['Q']:.4f}",
                f"{eq_virus_free['R']:.4f}",
                f"{eq_virus_free['V']:.4f}",
                f"{eq_virus_free['Total']:.4f}"
            ]
        })
        
        st.dataframe(df_free, use_container_width=True, hide_index=True)
        
        st.info("💡 **Interpretasi:** Semua komputer dalam kondisi Susceptible, tidak ada infeksi.")
    
    with col_eq2:
        st.subheader("🔴 Titik Ekuilibrium Endemik")
        st.caption("Kondisi: E ≠ 0, I ≠ 0 (Virus tetap ada)")
        
        if r0 > 1:
            eq_endemic = hitung_titik_ekuilibrium_endemik(params)
            
            if eq_endemic:
                df_endemic = pd.DataFrame({
                    'Kompartemen': ['S', 'E', 'I', 'Q', 'R', 'V', 'Total'],
                    'Nilai': [
                        f"{eq_endemic['S']:.4f}",
                        f"{eq_endemic['E']:.4f}",
                        f"{eq_endemic['I']:.4f}",
                        f"{eq_endemic['Q']:.4f}",
                        f"{eq_endemic['R']:.4f}",
                        f"{eq_endemic['V']:.4f}",
                        f"{eq_endemic['Total']:.4f}"
                    ]
                })
                
                st.dataframe(df_endemic, use_container_width=True, hide_index=True)
                
                st.warning("⚠️ **Interpretasi:** Virus akan tetap ada dalam jaringan pada tingkat konstan.")
        else:
            st.success("✅ **Tidak ada titik ekuilibrium endemik** karena R₀ < 1. Virus akan punah dari jaringan.")
    

    # PENJELASAN MATEMATIS
    st.markdown("---")
    st.subheader("Rumus Matematis")
    
    col_math1, col_math2 = st.columns(2)
    
    with col_math1:
        st.markdown("**Titik Ekuilibrium Bebas Virus:**")
        st.latex(r'''
        \begin{aligned}
        S &= N \\
        E &= I = Q = R = V = 0
        \end{aligned}
        ''')
        st.caption("Semua komputer dalam keadaan susceptible, tidak ada virus")
    
    with col_math2:
        st.markdown("**Reproduction Number (R₀):**")
        st.latex(r'''
        R_0 = \frac{\beta \gamma}{(\mu + \gamma)(\mu + \alpha + \delta + \eta)}
        ''')
        st.caption("Jumlah rata-rata komputer yang terinfeksi oleh 1 komputer terinfeksi")
    

    # PENJELASAN DETAIL
    st.markdown("---")
    st.subheader("Penjelasan Detail")
    
    tab1, tab2, tab3 = st.tabs(["🟢 Bebas Virus", "🔴 Endemik", "📈 R₀"])
    
    with tab1:
        st.markdown("""
        ### Titik Ekuilibrium Bebas Virus
        
        **Definisi:**
        - Kondisi di mana **tidak ada virus** dalam jaringan komputer
        - Semua komputer berada dalam kondisi **Susceptible** (rentan)
        
        **Syarat Matematis:**
        ```
        E = 0 (Tidak ada komputer Exposed)
        I = 0 (Tidak ada komputer Infectious)
        Q = 0 (Tidak ada komputer Quarantined)
        R = 0 (Tidak ada komputer Recovered)
        V = 0 (Tidak ada komputer Vaccinated)
        S = N (Semua komputer Susceptible)
        ```
        
        **Kapan Tercapai?**
        - Ketika **R₀ < 1**
        - Virus tidak dapat menyebar secara efektif
        - Sistem secara alami akan menuju kondisi ini
        
        **Interpretasi:**
        - Jaringan dalam kondisi **aman**
        - Tidak diperlukan intervensi khusus
        - Maintenance standar sudah cukup
        """)
    
    with tab2:
        st.markdown("""
        ### Titik Ekuilibrium Endemik
        
        **Definisi:**
        - Kondisi di mana virus **tetap ada** dalam jaringan pada tingkat konstan
        - Jumlah komputer terinfeksi tidak bertambah, tapi juga tidak hilang
        
        **Syarat Matematis:**
        ```
        E ≠ 0 (Ada komputer Exposed)
        I ≠ 0 (Ada komputer Infectious)
        Nilai S, E, I, Q, R, V konstan terhadap waktu
        ```
        
        **Kapan Tercapai?**
        - Ketika **R₀ > 1**
        - Virus dapat menyebar secara efektif
        - Sistem akan stabil pada tingkat infeksi tertentu
        
        **Interpretasi:**
        - Jaringan dalam kondisi **terinfeksi permanen**
        - Diperlukan intervensi untuk menurunkan R₀
        - Strategi: tingkatkan vaksinasi (ρ), tingkatkan karantina (δ), kurangi kontak (β)
        """)
    
    with tab3:
        st.markdown(f"""
        ### Reproduction Number (R₀)
        
        **Nilai Saat Ini: {r0:.6f}**
        
        **Definisi:**
        - Jumlah rata-rata komputer yang akan **terinfeksi** oleh **satu komputer terinfeksi**
        - Dalam populasi yang sepenuhnya rentan (susceptible)
        
        **Interpretasi:**
        
        1. **R₀ < 1:** ✅
           - Setiap komputer terinfeksi menginfeksi kurang dari 1 komputer lain
           - Virus akan **punah** dari jaringan
           - Sistem menuju **titik ekuilibrium bebas virus**
        
        2. **R₀ = 1:** 
           - Kondisi **threshold kritis**
           - Setiap komputer terinfeksi menginfeksi tepat 1 komputer lain
           - Sistem dalam keadaan **tidak stabil**
        
        3. **R₀ > 1:** ⚠️
           - Setiap komputer terinfeksi menginfeksi lebih dari 1 komputer lain
           - Virus akan **menyebar** dan menjadi **endemik**
           - Sistem menuju **titik ekuilibrium endemik**
        
        **Cara Menurunkan R₀:**
        - ⬆️ Tingkatkan **γ** (percepat deteksi Exposed → Infectious)
        - ⬇️ Kurangi **β** (kurangi kontak/isolasi jaringan)
        - ⬆️ Tingkatkan **δ** (percepat karantina)
        - ⬆️ Tingkatkan **η** (percepat recovery)
        - ⬆️ Tingkatkan **α** (remove infected nodes)
        """)