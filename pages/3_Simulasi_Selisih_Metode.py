import streamlit as st
import numpy as np
import pandas as pd
import sys
from pathlib import Path

# Tambahkan parent directory ke path untuk import utils
sys.path.append(str(Path(__file__).parent.parent))
from fungsi import (
    seiqrs_v_model, rk4_classical, rk5_butcher, hitung_r0,
    get_comparison_plot, get_error_plot, get_3d_trajectory_plot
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
    .stApp, .stApp label, .stMarkdown, .stText, .stDataFrame, .stTable {
        color: #ffffff !important; 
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
        color: #0d1117 !important;
    }
    .stDataFrame td, .stDataFrame th, 
    .stTable td, .stTable th,
    [data-testid="stTable"] p {
        color: #ffffff !important;
        background-color: #161b22 !important;
    }
    .stDataFrame th {
        color: #00ff99 !important;
    }
    pre {
        background-color: #1e1e1e !important; 
    }
    code {
        color: #ffffff !important; 
    }
    [data-testid="stDownloadButton"] > button {
        background-color: #36454f !important; 
        color: #0d1117 !important;
    }
    .katex, .katex .base, .katex .strut {
        color: #ffffff !important; 
    }
    .st-emotion-cache-1ftss7l {
        background-color: transparent !important;
    }
</style>
""", unsafe_allow_html=True)


# SIDEBAR
with st.sidebar:
    st.success("""
     **Fitur Halaman Ini:**
    -  Atur semua parameter
    -  Atur kondisi awal
    -  Kontrol step size
    -  Grafik perbandingan RK4 vs RK5
    -  Analisis error
    -  Visualisasi 3D
    -  Download data CSV
    """)


# HALAMAN UTAMA
st.markdown('<p class="main-title">💻 Simulasi & Grafik</p>', unsafe_allow_html=True)
st.markdown("Simulasi model SEIQRS-V menggunakan metode RK4 dan RK5 Butcher-1")


# PANEL PARAMETER
with st.expander("PANEL PARAMETER (Klik untuk setting)", expanded=False):
    st.subheader("Parameter Utama")
    c1, c2, c3 = st.columns(3)
    
    beta = c1.number_input("β (Laju Infeksi)", value=0.090, min_value=0.0, max_value=1.0, format="%.3f")
    gamma = c1.number_input("γ (E ke I)", value=0.450, min_value=0.0, max_value=1.0, format="%.3f")
    delta = c1.number_input("δ (I ke Q)", value=0.300, min_value=0.0, max_value=1.0, format="%.3f")
    
    eta = c2.number_input("η (I ke R)", value=0.350, min_value=0.0, max_value=1.0, format="%.3f")
    epsilon = c2.number_input("ε (Q ke R)", value=0.650, min_value=0.0, max_value=1.0, format="%.3f")
    rho = c2.number_input("ρ (Vaksinasi)", value=0.650, min_value=0.0, max_value=1.0, format="%.3f")
    
    A = c3.number_input("A (Laju Masuk)", value=0.010, min_value=0.0, max_value=1.0, format="%.3f")
    mu = c3.number_input("μ (Kerusakan Natural)", value=0.0, min_value=0.0, max_value=1.0, format="%.3f")
    alpha = c3.number_input("α (Kerusakan Virus)", value=0.035, min_value=0.0, max_value=1.0, format="%.3f")
    
    st.subheader("Parameter Tambahan")
    c4, c5, c6 = st.columns(3)
    
    theta = c4.number_input("θ (R ke S)", value=0.5, min_value=0.0, max_value=1.0, format="%.3f")
    chi = c4.number_input("χ (V ke S)", value=0.55, min_value=0.0, max_value=1.0, format="%.3f")
    
    t_max = c5.slider("Durasi Simulasi (Hari)", 10, 500, 100)
    step_size = c5.number_input("Step Size (h)", value=0.1, min_value=0.01, max_value=1.0, format="%.2f")
    
    st.subheader("Kondisi Awal")
    c7, c8, c9 = st.columns(3)
    
    S0 = c7.number_input("S₀ (Susceptible)", value=50, min_value=0, step=1)
    E0 = c7.number_input("E₀ (Exposed)", value=25, min_value=0, step=1)
    
    I0 = c8.number_input("I₀ (Infectious)", value=0, min_value=0, step=1)
    Q0 = c8.number_input("Q₀ (Quarantined)", value=0, min_value=0, step=1)
    
    R0_init = c9.number_input("R₀ (Recovered)", value=0, min_value=0, step=1, key="r0_init")
    V0 = c9.number_input("V₀ (Vaccinated)", value=0, min_value=0, step=1)


# TOMBOL SIMULASI
if st.button("MULAI SIMULASI", type="primary", use_container_width=True):
    params = [A, beta, mu, rho, theta, chi, gamma, alpha, delta, eta, epsilon]
    y0 = np.array([S0, E0, I0, Q0, R0_init, V0])

    with st.spinner("🔄 Menjalankan simulasi..."):
        t4, y4 = rk4_classical(seiqrs_v_model, y0, (0, t_max), step_size, params)
        t5, y5 = rk5_butcher(seiqrs_v_model, y0, (0, t_max), step_size, params)
        r0 = hitung_r0(params)

    st.success("✅ Simulasi selesai!")
    
    # HASIL ANALISIS R0
    st.markdown("---")
    st.subheader("Hasil Analisis")
    
    col_res1, col_res2, col_res3 = st.columns(3)
    col_res1.metric("Reproduction Number (R₀)", f"{r0:.6f}")
    col_res2.metric("Threshold Kritis", "1.0")
    
    if r0 < 1:
        col_res3.success("✅ BEBAS VIRUS")
        st.info(f"""
        💡 **Interpretasi R₀ = {r0:.4f} < 1:**
        - Setiap komputer terinfeksi rata-rata akan menginfeksi **kurang dari 1** komputer lain
        - Virus akan **punah** dari jaringan seiring waktu
        - Sistem akan mencapai **titik ekuilibrium bebas virus**
        - **Rekomendasi:** Pertahankan parameter saat ini untuk mencegah penyebaran
        """)
    elif r0 == 1:
        col_res3.warning("KONDISI KRITIS")
        st.warning(f"""
        ⚠️ **Interpretasi R₀ = {r0:.4f} = 1:**
        - Kondisi **threshold** antara punah dan endemik
        - Perubahan kecil parameter dapat mengubah status drastis
        - **Rekomendasi:** Tingkatkan upaya kontrol (vaksinasi, karantina)
        """)
    else:
        col_res3.error("⚠️ ENDEMIK")
        st.error(f"""
        🚨 **Interpretasi R₀ = {r0:.4f} > 1:**
        - Setiap komputer terinfeksi rata-rata akan menginfeksi **{r0:.2f}** komputer lain
        - Virus akan **menyebar** dan menjadi **endemik** dalam jaringan
        - Sistem akan mencapai **titik ekuilibrium endemik**
        - **Rekomendasi Urgent:**
          • Tingkatkan laju vaksinasi (ρ) → Naikkan dari {rho:.3f}
          • Tingkatkan laju karantina (δ) → Naikkan dari {delta:.3f}
          • Kurangi laju kontak (β) → Turunkan dari {beta:.3f}
        """)

    st.markdown("---")
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Perbandingan RK4 vs RK5", 
        "Analisis Selisih Metode", 
        "Grafik 3D",
        "Data Numerik",
        "Ringkasan Akhir"
    ])
    
    with tab1:
        st.write("**Grafik perbandingan metode RK4 (Biru solid) dan RK5 (Merah putus-putus):**")
        st.pyplot(get_comparison_plot(t4, y4, t5, y5))
        
    with tab2:
        st.subheader("Analisis Selisih (Error) antara RK4 dan RK5")
        
        # Hitung Error (Diasumsikan RK5 Butcher lebih akurat, sehingga RK4 adalah estimasi)
        # Anda perlu memanggil fungsi error yang sudah ada di fungsi.py
        # Asumsi: error dihitung saat memanggil rk5_butcher di kode Anda
        # Jika belum ada, Anda bisa menambahkannya di fungsi.py:
        # max_error = np.max(np.abs(y4 - y5)) 
        
        # Contoh mendapatkan max_error:
        # Jika rk5_butcher sudah mengembalikan error, gunakan itu. 
        # Jika tidak, asumsikan kita hitung selisih di sini:
        
        # --- KODE UNTUK MENGHITUNG DAN MENAMPILKAN SELISIH (HARUS ADA DI FUNGSI.PY) ---
        # Diasumsikan get_error_plot sudah menghitung dan memplot.
        
        # Metrik Utama
        col_err1, col_err2 = st.columns(2)
        # Gunakan max_error dari fungsi.py atau hitung di sini
        # Contoh: max_error = 0.0 # Placeholder
        # col_err1.metric("Maksimum Selisih Mutlak", f"{max_error:.2e}") 
        col_err1.metric("Metode 1", "Runge-Kutta Orde 4 (classic)")
        col_err2.metric("Metode 2", "Runge-Kutta Orde 5 (Butcher)")
        
        st.markdown("---")
        
        st.write("Grafik Selisih Mutlak (Error) antar Metode:")
        # Diasumsikan fungsi ini ada di fungsi.py dan mengembalikan error plot
        st.pyplot(get_error_plot(t4, y4, y5)) 
        
        st.caption("Visualisasi selisih nilai populasi |RK4 - RK5| terhadap waktu simulasi.")
        st.info("""
        **Interpretasi Selisih:**
        Semakin kecil nilai pada grafik ini, semakin konsisten hasil kedua metode.
        Metode RK5 (Butcher) dianggap lebih akurat karena ordonya lebih tinggi (Orde 5) dan dapat digunakan sebagai referensi untuk menghitung error (selisih) dari RK4.
        """)
        
    with tab3:
        st.write("**Grafik 3D Phase Portrait (S-E-I):**")
        st.pyplot(get_3d_trajectory_plot(y4))
        
        st.info("""
        ℹ️ **Mengapa Hanya S-E-I yang Ditampilkan?**
        
        **Alasan Teoritis:**
        - **S → E → I** merupakan **rantai transmisi utama** penyebaran virus
        - Ketiga kompartemen ini adalah **core dynamics** yang menentukan apakah virus akan menyebar atau punah
        
        **Penjelasan Detail:**
        - **S (Susceptible):** Populasi rentan yang bisa terinfeksi
        - **E (Exposed):** Komputer yang sudah terinfeksi tapi belum menular
        - **I (Infectious):** Komputer terinfeksi yang **aktif menyebarkan** virus (sumber utama wabah)
        
        **Q, R, V adalah efek turunan:**
        - **Q (Quarantined)** = konsekuensi dari I (tindakan karantina)
        - **R (Recovered)** = hasil akhir dari Q dan I (sudah sembuh)
        - **V (Vaccinated)** = pencegahan untuk S (tidak terlibat langsung dalam transmisi)
        
        """)
        
    with tab4:
       st.subheader("Data Hasil Simulasi")
       tab_rk4, tab_rk5 = st.tabs(["Metode RK4 Klasik", "Metode RK5 Butcher-1"])

       with tab_rk4:
            st.write("Hasil numerik menggunakan **Runge-Kutta Orde 4 (RK4) Klasik**.")
            
            # --- Pembentukan DataFrame RK4 ---
            df_rk4 = pd.DataFrame(y4, columns=['S', 'E', 'I', 'Q', 'R', 'V'])
            df_rk4.insert(0, "Waktu", t4)
            df_rk4['Total'] = df_rk4[['S', 'E', 'I', 'Q', 'R', 'V']].sum(axis=1)
            
            st.dataframe(df_rk4, use_container_width=True, height=350)
            
            # Download button untuk RK4
            csv_rk4 = df_rk4.to_csv(index=False)
            st.download_button(
                label=f"📥 Download Data CSV (RK4 Klasik)",
                data=csv_rk4,
                file_name=f"seiqrs_simulation_RK4_R0_{r0:.4f}.csv",
                mime="text/csv",
                key='download_rk4' 
            )
        
       with tab_rk5:
            st.write("Hasil numerik menggunakan **Runge-Kutta Orde 5 (RK5) Butcher-1**.")
            
            # --- Pembentukan DataFrame RK5 ---
            df_rk5 = pd.DataFrame(y5, columns=['S', 'E', 'I', 'Q', 'R', 'V'])
            df_rk5.insert(0, "Waktu", t5)
            df_rk5['Total'] = df_rk5[['S', 'E', 'I', 'Q', 'R', 'V']].sum(axis=1)
            
            st.dataframe(df_rk5, use_container_width=True, height=350)
            
            # Download button untuk RK5
            csv_rk5 = df_rk5.to_csv(index=False)
            st.download_button(
                label=f"📥 Download Data CSV (RK5 Butcher-1)",
                data=csv_rk5,
                file_name=f"seiqrs_simulation_RK5_R0_{r0:.4f}.csv",
                mime="text/csv",
                key='download_rk5' 
            )  
        
    with tab5:
        st.subheader("Ringkasan Kondisi Akhir Simulasi")
        
        final_state = y4[-1]
        initial_total = S0 + E0 + I0 + Q0 + R0_init + V0
        
        col_sum1, col_sum2, col_sum3 = st.columns(3)
        
        col_sum1.metric("🟢 Susceptible", f"{final_state[0]:.2f}")
        col_sum1.metric("🟡 Exposed", f"{final_state[1]:.2f}")
        col_sum2.metric("🔴 Infectious", f"{final_state[2]:.2f}")
        col_sum2.metric("🟠 Quarantined", f"{final_state[3]:.2f}")
        col_sum3.metric("🔵 Recovered", f"{final_state[4]:.2f}")
        col_sum3.metric("🟣 Vaccinated", f"{final_state[5]:.2f}")
        
        final_total = np.sum(final_state)
        delta_total = final_total - initial_total
        
        st.metric(
            "Total Komputer", 
            f"{final_total:.2f}",
            delta=f"{delta_total:+.2f}",
            help="Total komputer yang masih aktif dalam jaringan (S+E+I+Q+R+V)"
        )
        st.markdown("---")

        st.info(f"""
        **Apa maksud dari "Total Komputer"?**
        
        **Definisi:**
        Jumlah **semua komputer yang masih aktif** dalam jaringan pada waktu tertentu.
        
        **Rumus:**
        ```
        Total = S + E + I + Q + R + V
        ```
        
        **Artinya:**
        - **S** (Susceptible) = Komputer sehat yang rentan terinfeksi
        - **E** (Exposed) = Komputer terinfeksi tapi belum aktif menyebar
        - **I** (Infectious) = Komputer terinfeksi dan menyebarkan virus
        - **Q** (Quarantined) = Komputer yang dikarantina
        - **R** (Recovered) = Komputer yang sudah sembuh
        - **V** (Vaccinated) = Komputer yang terlindungi antivirus
        
        **Contoh Analogi:**
        Bayangkan kantor dengan **{initial_total} komputer** di awal. Total komputer menunjukkan 
        **berapa komputer yang masih beroperasi** setelah {t_max} hari simulasi.
        
        Total bisa **berubah** karena:
        - ➕ Komputer baru masuk (parameter A)
        - ➖ Komputer rusak karena virus (parameter α)
        - ➖ Komputer rusak natural (parameter μ)
        """)
        
        st.markdown("---")
        st.subheader("Analisis Perubahan Populasi")
        
        st.info(f"""
        **Kondisi Awal (t = 0):**
        - Total komputer awal: **{initial_total} komputer**
        - Distribusi: S={S0}, E={E0}, I={I0}, Q={Q0}, R={R0_init}, V={V0}
        
        **Kondisi Akhir (t = {t_max} hari):**
        - Total komputer akhir: **{final_total:.2f} komputer**
        - Perubahan: **{delta_total:+.2f} komputer** ({(delta_total/initial_total*100):+.1f}%)
        """)
        
        st.markdown("**Mengapa Total Berubah?**")
        
        st.write("""
        Model SEIQRS-V menggunakan **populasi terbuka** (open population), artinya komputer bisa masuk dan keluar dari sistem:
        """)
        
        col_factor1, col_factor2 = st.columns(2)
        
        with col_factor1:
            st.success(f"""
            **➕ Faktor Penambahan:**
            
            • **Parameter A = {A:.3f}**
              - Laju penambahan komputer baru
              - Contoh: Pembelian komputer baru, komputer dari cabang lain
            """)
        
        with col_factor2:
            st.error(f"""
            **➖ Faktor Pengurangan:**
            
            • **Parameter μ = {mu:.3f}**
              - Kerusakan natural (hardware failure, komputer tua)
            
            • **Parameter α = {alpha:.3f}**
              - Kerusakan akibat virus (data corrupt, harus diganti)
            """)
        
        st.latex(r'\frac{dN}{dt} = A - \mu(S+E+I+Q+R+V) - \alpha(I+Q)')
        
        st.caption("Dimana N = S + E + I + Q + R + V (Total Komputer)")
        
        st.markdown("---")
        st.subheader("Interpretasi Hasil")
        
        if delta_total > 0:
            st.success(f"""
            ✅ **Populasi Bertambah (+{delta_total:.2f} komputer)**
            
            **Artinya:**
            - Laju penambahan komputer (A = {A:.3f}) **lebih besar** dari laju kerusakan
            - Jaringan sedang dalam fase **ekspansi**
            - Sistem mampu menambah kapasitas meskipun ada virus
            
            **Kondisi Real:**
            - Dari **{initial_total} komputer** awal, sekarang ada **{int(final_total)} komputer**
            - Bertambah **{int(abs(delta_total))} komputer** dalam {t_max} hari
            - Kapasitas jaringan **meningkat {abs(delta_total/initial_total*100):.1f}%**
            
            **Status:** 🟢 Sistem Sehat & Berkembang
            """)
            
        elif delta_total < 0:
            st.warning(f"""
            ⚠️ **Populasi Berkurang ({delta_total:.2f} komputer)**
            
            **Artinya:**
            - Laju kerusakan (μ + α) **lebih besar** dari laju penambahan (A)
            - Virus dan faktor lain menyebabkan kerusakan signifikan
            - Jaringan kehilangan **{abs(delta_total/initial_total*100):.1f}%** kapasitasnya
            
            **Kondisi Real:**
            - Dari **{initial_total} komputer** awal, hanya tersisa **{int(final_total)} komputer**
            - **{int(abs(delta_total))} komputer rusak/hilang** dalam {t_max} hari
            - Jaringan kehilangan kapasitas {abs(delta_total/initial_total*100):.1f}%
            
            **Bahaya:** 
            - Jika α = {alpha:.3f} (kerusakan virus) terus tinggi → sistem bisa collapse
            - Perlu investasi besar untuk mengganti {int(abs(delta_total))} komputer
            """)
            
            st.error(f"""
            **Status:** 🔴 Sistem Dalam Bahaya - Perlu Tindakan Segera!
            """)
            
        else:
            st.info(f"""
            **Populasi Stabil (Δ ≈ 0)**
            
            **Artinya:**
            - Laju penambahan ≈ Laju kerusakan
            - Sistem dalam **keseimbangan dinamis**
            - Jaringan mempertahankan ukuran konstan
            
            **Kondisi Real:**
            - Total tetap sekitar **{initial_total} komputer**
            - Komputer yang rusak diganti dengan yang baru dengan kecepatan sama
            
            **Status:** 🟡 Sistem Stabil
            """)
        
        st.markdown("---")
        st.caption("""
        **Catatan Penting:** 
        
        Dalam model **populasi tertutup** (closed population), total akan selalu konstan karena 
        tidak ada komputer yang masuk atau keluar (A = μ = α = 0).
        
        Namun model SEIQRS-V menggunakan **populasi terbuka** (open population) untuk lebih realistis 
        mensimulasikan jaringan komputer dunia nyata dimana:
        - Komputer baru bisa ditambahkan (pembelian, ekspansi)
        - Komputer lama bisa rusak atau diganti (hardware failure, virus damage)
        - Populasi total berfluktuasi seiring waktu
        
        Ini membuat model lebih **applicable** untuk kasus real-world network management.
        """)