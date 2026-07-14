import streamlit as st

# KONFIGURASI TAMPILAN
st.set_page_config(
    page_title="SEIQRS-V Analyzer", 
    layout="wide", 
    page_icon="💻",
    initial_sidebar_state="expanded"
)

# CSS STYLING
st.markdown("""
<style>
    /* Background Utama Gelap Pekat */
    .stApp {
        background-color: #0d1117;
    }
    
    /* JUDUL UTAMA - Putih*/
    .main-title {
        font-size: 3.5rem;
        font-weight: 900;
        color: #ffffff;
        text-shadow: 0px 0px 15px rgba(88, 166, 255, 0.8);
        margin-bottom: 5px;
    }
    
    /* SUBJUDUL - Putih Terang */
    .subtitle {
        font-size: 1.5rem;
        font-weight: 700;
        color: #e6edf3;
        margin-bottom: 30px;
    }

    /* KARTU KONTEN */
    .card {
        background-color: #161b22;
        border: 2px solid #58a6ff;
        border-radius: 15px;
        padding: 25px;
        margin-bottom: 25px;
        box-shadow: 0 0 15px rgba(88, 166, 255, 0.1);
    }

    /* JUDUL DALAM KARTU */
    .card-title {
        color: #58a6ff;
        font-size: 1.8rem;
        font-weight: 900;
        margin-bottom: 15px;
        border-bottom: 2px solid #30363d;
        padding-bottom: 10px;
        max-width: 600px;
    }

    /* ISI TEKS - PUTIH MUTLAK & TEBAL */
    .card-text {
        color: #ffffff !important;
        font-size: 1.1rem;
        font-weight: 600;
        line-height: 1.8;
        text-align: justify;
    }

    /* KOTAK ANGGOTA KELOMPOK */
    .member-box {
        background: #21262d;
        border-left: 8px solid #238636;
        padding: 15px;
        margin-top: 15px;
        border-radius: 8px;
    }

    .member-name {
        color: #ffffff;
        font-weight: 900;
        font-size: 1.3rem;
    }
    
    .member-nim {
        color: #7ee787;
        font-weight: 700;
        font-size: 1.1rem;
    }
            
    .katex, .katex .base, .katex .strut {
        color: #ffffff !important; 
    }
</style>
""", unsafe_allow_html=True)

# SIDEBAR INFO
with st.sidebar:
    st.sidebar.title("SEIQRS-V Analyzer") 

# HALAMAN BERANDA
st.markdown('<p class="main-title">Visualisasi Numerik SEIQRS-V</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Analisis Penyebaran Malware: RK4 vs RK5 Butcher-1</p>', unsafe_allow_html=True)

col1, col2 = st.columns([1.5, 1])

with col1:
    # Latar Belakang
    st.markdown("""
    <div class="card">
        <div class="card-title">📖 Latar Belakang Masalah</div>
        <div class="card-text">
            Penyebaran virus komputer dalam jaringan memiliki pola yang mirip dengan epidemi penyakit. 
            Untuk menganalisis hal ini, digunakan model <b>SEIQRS-V</b> (Susceptible, Exposed, Infectious, 
            Quarantined, Recovered, Vaccinated).
            <br><br>
            Penelitian ini bertujuan membandingkan akurasi metode numerik <b>Runge-Kutta Orde 4</b> 
            dan <b>Runge-Kutta Orde 5 (Butcher-1)</b> dalam menyelesaikan sistem persamaan diferensial model tersebut. 
            Hasil simulasi akan menunjukkan dinamika penyebaran virus serta efektivitas karantina dan vaksinasi.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Rumus Matematika
    st.markdown("""
    <div class="card">
        <div class="card-title">➗ Persamaan Model</div>
        <div class="card-text">Sistem Persamaan Diferensial yang digunakan:</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.latex(r'''
    \begin{aligned}
    \frac{dS}{dt} &= A - \beta SI - \mu S - \rho S + \theta R + \chi V \\
    \frac{dE}{dt} &= \beta SI - \mu E - \gamma E \\
    \frac{dI}{dt} &= \gamma E - \mu I - \alpha I - \delta I - \eta I \\
    \frac{dQ}{dt} &= \delta I - \mu Q - \alpha Q - \epsilon Q \\
    \frac{dR}{dt} &= \epsilon Q - \mu R - \theta R + \eta I \\
    \frac{dV}{dt} &= \rho S - \mu V - \chi V
    \end{aligned}
    ''')
    
    # Penjelasan R0
    st.markdown("""
    <div class="card">
        <div class="card-title">🎯 Reproduction Number (R₀)</div>
        <div class="card-text">
            <b>R₀</b> menunjukkan jumlah rata-rata komputer yang akan terinfeksi oleh satu komputer terinfeksi 
            dalam populasi yang rentan.<br><br>
            <b>• R₀ < 1:</b> Virus akan punah dari jaringan (Disease-Free Equilibrium)<br>
            <b>• R₀ = 1:</b> Kondisi kritis (threshold)<br>
            <b>• R₀ > 1:</b> Virus akan menyebar dan menjadi endemik dalam jaringan
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.latex(r'R_0 = \frac{\beta \gamma}{(\mu + \gamma)(\mu + \alpha + \delta + \eta)}')

with col2:
    # Penjelasan Parameter
    st.markdown("""
    <div class="card">
        <div class="card-title">📚 Penjelasan Parameter</div>
        <div class="card-text" style="font-size: 0.95rem;">
            <b>β</b> - Laju kontak virus terhadap Susceptible<br>
            <b>γ</b> - Laju perpindahan Exposed → Infectious<br>
            <b>δ</b> - Laju karantina (Infectious → Quarantined)<br>
            <b>η</b> - Laju recovery langsung (Infectious → Recovered)<br>
            <b>ε</b> - Laju recovery dari karantina (Quarantined → Recovered)<br>
            <b>ρ</b> - Laju vaksinasi (Susceptible → Vaccinated)<br>
            <b>α</b> - Laju kerusakan komputer akibat virus<br>
            <b>μ</b> - Laju kerusakan natural (bukan virus)<br>
            <b>θ</b> - Laju kehilangan imunitas (Recovered → Susceptible)<br>
            <b>χ</b> - Laju kehilangan vaksin (Vaccinated → Susceptible)<br>
            <b>A</b> - Laju penambahan komputer baru ke jaringan
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Anggota Kelompok
    st.markdown("""
    <div class="card">
        <div class="card-title">👥 Kelompok 7</div>
        <div class="member-box">
            <div class="member-name">Naufal Aqiilah Asra</div>
            <div class="member-nim">4241250020</div>
        </div>
        <div class="member-box">
            <div class="member-name">Angelica Barus</div>
            <div class="member-nim">4243250029</div>
        </div>
        <div class="member-box">
            <div class="member-name">Gus Rosauli Pandiangan</div>
            <div class="member-nim">4243250055</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #7d8590; padding: 20px;">
    <p><b>Aplikasi Analisis Numerik Model SEIQRS-V</b></p>
    <p>Berdasarkan jurnal: "Analisis Numerik Model SEIQRS-V untuk Penyebaran Virus pada Jaringan Komputer"</p>
    <p>Computatio: Journal of Computer Science and Information Systems, 2(2), 2018</p>
</div>
""", unsafe_allow_html=True)