import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import io

# ==========================================
# CONFIG Halaman & Tema
# ==========================================
st.set_page_config(
    page_title="NanoNucleid Analyzer",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# AMUNISI CSS AGRESIF: Memaksa Streamlit ganti total ke tema Ungu Kosmik & Glassmorphism
st.markdown("""
    <style>
    /* 1. Paksa Background Utama Berubah Jadi Ungu Gelap Antariksa */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: linear-gradient(135deg, #0f001e 0%, #1f003a 50%, #0d001a 100%) !important;
        background-color: #0f001e !important;
    }
    
    /* 2. Paksa Semua Teks/Font Menjadi Putih Bersih */
    .stMarkdown, .stMarkdown p, label, p, span, div, .stText {
        color: #FFFFFF !important;
        font-family: 'Poppins', sans-serif !important;
    }
    
    /* 3. Perbaiki Judul Aplikasi Agar Menyala Neon Cyan/Purple */
    h1 {
        color: #00F5D4 !important;
        font-weight: 700 !important;
        text-shadow: 0 0 20px rgba(0, 245, 212, 0.6) !important;
    }
    h2, h3 {
        color: #C77DFF !important;
        font-weight: 600 !important;
    }
    
    /* 4. Paksa Kotak Abu-Abu Metrik Jadi Efek Kaca Transparan Keren (Glassmorphism) */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.06) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 16px !important;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37) !important;
        padding: 20px !important;
    }
    
    /* Warna Angka Metrik (Neon Cyan Menyala Kontras) */
    div[data-testid="stMetricValue"] > div {
        color: #00F5D4 !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    /* Warna Label Metrik */
    div[data-testid="stMetricLabel"] > div {
        color: #E0AAFF !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.5px;
    }
    
    /* 5. Paksa Kotak Dropzone Upload File Jadi Ungu Keren */
    section[data-testid="stFileUploaderDropzone"] {
        background: rgba(157, 78, 221, 0.1) !important;
        border: 2px dashed #9D4EDD !important;
        border-radius: 14px !important;
    }
    section[data-testid="stFileUploaderDropzone"]:hover {
        background: rgba(157, 78, 221, 0.2) !important;
        border-color: #C77DFF !important;
    }
    
    /* Tombol Upload File Bawaan */
    button[data-testid="baseButton-secondary"] {
        background-color: #5A189A !important;
        color: white !important;
        border: 1px solid #9D4EDD !important;
    }
    
    /* 6. Desain Tombol Download / Button Utama */
    .stButton>button {
        background: linear-gradient(135deg, #7209B7, #4CC9F0) !important;
        color: white !important;
        border: 1px solid rgba(255,255,255,0.2) !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        box-shadow: 0 4px 15px rgba(76, 201, 240, 0.3) !important;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #4CC9F0, #00F5D4) !important;
        color: #0f001e !important;
        box-shadow: 0 6px 20px rgba(0, 245, 212, 0.6) !important;
    }
    
    /* 7. Desain Tabel Data Biar Selaras */
    div[data-testid="stTable"] table {
        background-color: rgba(255, 255, 255, 0.04) !important;
        color: #FFFFFF !important;
        border-radius: 12px !important;
        border-collapse: collapse !important;
        overflow: hidden !important;
    }
    th {
        background-color: rgba(90, 24, 154, 0.6) !important;
        color: #C77DFF !important;
    }
    td {
        border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# FUNGSI PARSER (FASTA & FASTQ)
# ==========================================
def parse_fasta(text):
    sequences = []
    lines = text.splitlines()
    current_name = None
    current_seq = []
    
    for line in lines:
        line = line.strip()
        if line.startswith('>'):
            if current_name:
                sequences.append({"name": current_name, "sequence": "".join(current_seq).upper()})
            current_name = line[1:]
            current_seq = []
        elif line:
            current_seq.append(line)
            
    if current_name:
        sequences.append({"name": current_name, "sequence": "".join(current_seq).upper()})
    return sequences

def parse_fastq(text):
    sequences = []
    lines = text.splitlines()
    for i in range(0, len(lines), 4):
        if i < len(lines) and lines[i].startswith('@'):
            name = lines[i][1:].strip()
            sequence = lines[i+1].strip().upper() if i+1 < len(lines) else ''
            if name and sequence:
                sequences.append({"name": name, "sequence": sequence})
    return sequences

# ==========================================
# HEADER UTAMA APLIKASI
# ==========================================
st.title("🧬 NanoNucleid Analyzer")
st.markdown("<p style='color:#E0AAFF; font-size:1.2rem; font-weight:300;'>Fast • Accurate • Interactive Cosmic DNA Analysis</p>", unsafe_allow_html=True)
st.write("---")

# ==========================================
# UPLOAD SECTION
# ==========================================
st.subheader("📂 Upload File FASTA / FASTQ")
uploaded_file = st.file_uploader(
    "Pilih atau drop file DNA berformat (.fasta, .fa, .fastq, .fq)", 
    type=["fasta", "fa", "fastq", "fq"]
)

if uploaded_file is not None:
    stringio = io.StringIO(uploaded_file.getvalue().decode("utf-8"))
    file_content = stringio.read()
    file_ext = uploaded_file.name.split('.')[-1].lower()
    
    if file_ext in ['fastq', 'fq']:
        parsed_data = parse_fastq(file_content)
    else:
        parsed_data = parse_fasta(file_content)
        
    if not parsed_data:
        st.error("Gagal mendeteksi sequence valid dari file yang dimasukkan.")
    else:
        # ==========================================
        # CORE ANALYSIS ENGINE
        # ==========================================
        rows = []
        global_A, global_T, global_G, global_C, global_N = 0, 0, 0, 0, 0
        
        for item in parsed_data:
            st_seq = item["sequence"]
            length = len(st_seq)
            
            cA = st_seq.count('A')
            cT = st_seq.count('T')
            cG = st_seq.count('G')
            cC = st_seq.count('C')
            cN = sum(1 for char in st_seq if char not in 'ATGC')
            
            gc_pct = ((cG + cC) / length * 100) if length > 0 else 0
            at_pct = ((cA + cT) / length * 100) if length > 0 else 0
            gc_skew = (cG - cC) / (cG + cC) if (cG + cC) > 0 else 0
            at_skew = (cA - cT) / (cA + cT) if (cA + cT) > 0 else 0
            
            rows.append({
                "Sequence Name": item["name"],
                "Length (bp)": length,
                "GC Content (%)": round(gc_pct, 4),
                "AT Content (%)": round(at_pct, 4),
                "A": cA, "T": cT, "G": cG, "C": cC, "N (Unknown)": cN,
                "GC Skew": round(gc_skew, 4),
                "AT Skew": round(at_skew, 4),
                "raw_sequence": st_seq
            })
            
            global_A += cA; global_T += cT; global_G += cG; global_C += cC; global_N += cN
            
        df = pd.DataFrame(rows)
        total_sequences = len(df)
        total_length = df["Length (bp)"].sum()
        global_gc_pct = ((global_G + global_C) / total_length * 100) if total_length > 0 else 0
        global_at_pct = ((global_A + global_T) / total_length * 100) if total_length > 0 else 0
        
        formatted_seq_count = f"{total_sequences:,}".replace(",", ".")
        formatted_length_count = f"{total_length:,}".replace(",", ".")
        formatted_global_n = f"{global_N:,}".replace(",", ".")
        
        # ==========================================
        # RINGKASAN METRIK (GRID)
        # ==========================================
        st.write("### 📊 Ringkasan Ekstraksi Metrik")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Sequence", formatted_seq_count)
        m2.metric("Total Length (bp)", formatted_length_count)
        m3.metric("GC Content", f"{global_gc_pct:.2f}%")
        m4.metric("AT Content", f"{global_at_pct:.2f}%")
        
        # ==========================================
        # LAYOUT DUA KOLOM (TABEL KOMPOSISI & TOP 3)
        # ==========================================
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("### 🧬 Komposisi Nukleotida Global")
            comp_data = {
                "Basa": ["Adenin (A)", "Timin (T)", "Guanin (G)", "Sitosin (C)"],
                "Jumlah (bp)": [
                    f"{global_A:,}".replace(",", "."),
                    f"{global_T:,}".replace(",", "."),
                    f"{global_G:,}".replace(",", "."),
                    f"{global_C:,}".replace(",", ".")
                ],
                "Persentase": [
                    f"{(global_A/total_length*100):.2f}%" if total_length > 0 else "0%",
                    f"{(global_T/total_length*100):.2f}%" if total_length > 0 else "0%",
                    f"{(global_G/total_length*100):.2f}%" if total_length > 0 else "0%",
                    f"{(global_C/total_length*100):.2f}%" if total_length > 0 else "0%"
                ]
            }
            st.table(pd.DataFrame(comp_data))
            
        with col2:
            st.write("### 🏆 Top 3 Sequence GC Content")
            top3_df = df.sort_values(by="GC Content (%)", ascending=False).head(3)
            medals = ["🥇", "🥈", "🥉"]
            for idx, (_, row) in enumerate(top3_df.iterrows()):
                st.markdown(f"""
                <div style='background:rgba(255, 255, 255, 0.05); padding:12px; border-radius:10px; margin-bottom:10px; border-left: 5px solid #00F5D4; border-top: 1px solid rgba(255,255,255,0.05);'>
                    <strong style='color:#FFFFFF;'>{medals[idx]} {row['Sequence Name']}</strong><br/>
                    <span style='color:#ABC4FF; font-size:0.85rem;'>Panjang: {row['Length (bp)']} bp | <strong style='color:#00F5D4;'>GC: {row['GC Content (%)']:.1f}%</strong></span>
                </div>
                """, unsafe_allow_html=True)

        # ==========================================
        # VISUALISASI GRAFIK INTERAKTIF (PERBAIKAN WARNA)
        # ==========================================
        col3, col4 = st.columns(2)
        
        with col3:
            st.write("### 📊 Dot Plot Distribusi Reading Frame Start Codon (ATG)")
            sample_seq = df.iloc[0]["raw_sequence"]
            seq_len = len(sample_seq)
            atg_points = []
            
            for i in range(seq_len - 2):
                if sample_seq[i:i+3] == "ATG":
                    reading_frame = (i % 3) + 1
                    atg_points.append({"Posisi (bp)": i + 1, "Reading Frame": f"RF {reading_frame}"})
                    
            if atg_points:
                atg_df = pd.DataFrame(atg_points)
                
                fig_dot = px.scatter(
                    atg_df, x="Posisi (bp)", y="Reading Frame",
                    color="Reading Frame",
                    color_discrete_sequence=["#00F5D4", "#FF007F", "#FFB703"],
                    category_orders={"Reading Frame": ["RF 1", "RF 2", "RF 3"]}
                )
                fig_dot.update_traces(marker=dict(size=10, opacity=0.9, line=dict(width=1, color='#0f001e')))
                fig_dot.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)', 
                    plot_bgcolor='rgba(255, 255, 255, 0.03)',
                    font_color="#FFFFFF",
                    legend=dict(font=dict(color="#ABC4FF")),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.08)', title_font=dict(color="#ABC4FF")),
                    xaxis=dict(gridcolor='rgba(255,255,255,0.04)', range=[1, seq_len], title_font=dict(color="#ABC4FF"))
                )
                st.plotly_chart(fig_dot, use_container_width=True)
            else:
                st.info("Kodon ATG tidak ditemukan pada sequence pertama.")
                
        with col4:
            st.write("### ⭕ Diagram Lingkaran Komposisi ATGC Global")
            
            fig_pie = go.Figure(data=[go.Pie(
                labels=['Adenin (A)', 'Timin (T)', 'Guanin (G)', 'Sitosin (C)'],
                values=[global_A, global_T, global_G, global_C],
                hole=.3,
                marker=dict(colors=['#00F5D4', '#FF007F', '#FFB703', '#7209B7'])
            )])
            fig_pie.update_traces(
                textposition='inside', 
                textinfo='percent+label', 
                textfont=dict(size=13, color='#FFFFFF', weight='bold')
            )
            fig_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', 
                plot_bgcolor='rgba(0,0,0,0)',
                font_color="#FFFFFF", 
                showlegend=True,
                legend=dict(font=dict(color="#ABC4FF"), orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5)
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        # ==========================================
        # ANALISIS TAMBAHAN & EXPORT
        # ==========================================
        col5, col6 = st.columns(2)
        
        with col5:
            st.write("### 🔬 Analisis Tambahan")
            longest_row = df.loc[df['Length (bp)'].idxmax()]
            shortest_row = df.loc[df['Length (bp)'].idxmin()]
            
            st.markdown(f"""
            - **Rataan GC Skew:** <code style='color:#00F5D4; background-color:rgba(0,0,0,0.3);'>{df['GC Skew'].mean():.4f}</code>
            - **Rataan AT Skew:** <code style='color:#00F5D4; background-color:rgba(0,0,0,0.3);'>{df['AT Skew'].mean():.4f}</code>
            - **Sequence Terpanjang:** <code style='color:#FFB703; background-color:rgba(0,0,0,0.3);'>{longest_row['Sequence Name'].split()[0]} ({longest_row['Length (bp)']} bp)</code>
            - **Sequence Terpendek:** <code style='color:#FFB703; background-color:rgba(0,0,0,0.3);'>{shortest_row['Sequence Name'].split()[0]} ({shortest_row['Length (bp)']} bp)</code>
            - **Panjang Rata-rata:** <code style='color:#4CC9F0; background-color:rgba(0,0,0,0.3);'>{int(df['Length (bp)'].mean())} bp</code>
            - **Basa Tidak Diketahui (N):** <code style='color:#FF007F; background-color:rgba(0,0,0,0.3);'>{formatted_global_n}</code>
            """, unsafe_allow_html=True)
            
        with col6:
            st.write("### ⬇ Export CSV")
            st.write("Unduh laporan tabular lengkap hasil perhitungan metrik dari seluruh sekuens ke dalam file CSV.")
            
            csv_df = df.drop(columns=["raw_sequence"])
            csv_data = csv_df.to_csv(index=False).encode('utf-8')
            
            st.download_button(
                label="🚀 Download CSV Hasil Analisis Luar Angkasa",
                data=csv_data,
                file_name="nanonucleid_space_report.csv",
                mime="text/csv"
            )