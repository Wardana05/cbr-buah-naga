# app.py - CBR Diagnosa Penyakit Buah Naga (v4, versi sederhana)
# Jalankan dengan:  streamlit run app.py
import math
import streamlit as st
from data import PENYAKIT, GEJALA, BASIS_KASUS

st.set_page_config(page_title="CBR Buah Naga", page_icon="🐉")

# ---------------------------------------------------------------
# 1. DATA AWAL
# st.session_state = "memori" Streamlit selama halaman terbuka (pengganti database).
# Basis kasus disalin ke memori ini satu kali saja, saat aplikasi pertama dibuka.
# Setiap kasus berbentuk: {"id": "P1", "penyakit": "P1", "gejala": ["G1", ...]}
# ---------------------------------------------------------------
if "kasus" not in st.session_state:
    st.session_state.kasus = [
        {"id": kode, "penyakit": kode, "gejala": daftar}
        for kode, daftar in BASIS_KASUS.items()
    ]
if "hasil" not in st.session_state:
    st.session_state.hasil = None      # hasil perhitungan terakhir
    st.session_state.gejala_a = []     # gejala kasus baru terakhir


# ---------------------------------------------------------------
# 2. FUNGSI PERHITUNGAN (inti CBR, rumus tidak diubah)
# ---------------------------------------------------------------
def buat_vektor(daftar_gejala):
    # 22 angka: 1 jika gejala itu ada, 0 jika tidak. Contoh G6 -> posisi ke-6 = 1
    return [1 if kode in daftar_gejala else 0 for kode in GEJALA]


def panjang_vektor(vektor):
    # ||V|| = akar dari jumlah kuadrat. Karena isinya 0/1, = akar(jumlah angka 1)
    return math.sqrt(sum(x * x for x in vektor))


def hitung_kemiripan(gejala_a):
    # RETRIEVE: bandingkan kasus baru (A) dengan setiap kasus lama (B)
    norm_a = panjang_vektor(buat_vektor(gejala_a))
    hasil = []
    for k in st.session_state.kasus:
        norm_b = panjang_vektor(buat_vektor(k["gejala"]))
        sama = [g for g in gejala_a if g in k["gejala"]]
        dot = len(sama)                      # A.B = jumlah gejala yang sama
        nilai = dot / (norm_a * norm_b)      # S(A,B) = A.B / (||A|| x ||B||)
        hasil.append({
            "Kasus": k["id"],
            "Penyakit": PENYAKIT[k["penyakit"]],
            "Gejala sama": ", ".join(sama) if sama else "-",
            "A.B": dot,
            "||B||": round(norm_b, 4),
            "S(A,B)": round(nilai, 4),
            "Persen": round(nilai * 100, 2),
            "_nilai": nilai,
        })
    hasil.sort(key=lambda h: h["_nilai"], reverse=True)   # urut dari paling mirip
    return norm_a, hasil


# ---------------------------------------------------------------
# 3. TAMPILAN
# ---------------------------------------------------------------
st.title("🐉 Diagnosa Penyakit Buah Naga")
st.write("Metode: Case-Based Reasoning (CBR) dengan Cosine Similarity. "
         "Sumber data: Pratama dkk. (2022), Jurnal Smart Teknologi 4(1), 77-82.")

menu = st.sidebar.radio("Menu", ["Diagnosa", "Basis Kasus"])
st.sidebar.write(f"Jumlah kasus aktif: {len(st.session_state.kasus)}")

# ------------------------ HALAMAN BASIS KASUS ------------------------
if menu == "Basis Kasus":
    st.header("Basis Kasus")
    st.subheader("Data Penyakit")
    st.table({"Kode": list(PENYAKIT), "Nama": list(PENYAKIT.values())})
    st.subheader("Data Gejala")
    st.table({"Kode": list(GEJALA), "Gejala": list(GEJALA.values())})
    st.subheader("Kasus Aktif (1 = gejala ada)")
    tabel = {"Gejala": list(GEJALA)}
    for k in st.session_state.kasus:
        tabel[k["id"]] = [1 if g in k["gejala"] else 0 for g in GEJALA]
    st.dataframe(tabel, hide_index=True)

    if st.button("Hapus kasus tersimpan (K1, K2, ...)"):
        # sisakan hanya kasus awal (id-nya P1..P7)
        st.session_state.kasus = [k for k in st.session_state.kasus if k["id"] in PENYAKIT]
        st.rerun()

# ------------------------ HALAMAN DIAGNOSA ------------------------
else:
    st.header("1. Pilih Gejala")
    # multiselect mengembalikan daftar kode, misal ["G6", "G7", "G8"]
    pilihan = st.multiselect(
        "Gejala yang terlihat pada tanaman:",
        options=list(GEJALA),
        format_func=lambda kode: f"{kode} - {GEJALA[kode]}",
    )

    if st.button("Hitung Kemiripan"):
        if not pilihan:
            st.warning("Pilih minimal satu gejala terlebih dahulu.")
        else:
            norm_a, hasil = hitung_kemiripan(pilihan)
            st.session_state.hasil = (norm_a, hasil)
            st.session_state.gejala_a = list(pilihan)

    # Hasil disimpan di session_state supaya tidak hilang saat tombol lain ditekan
    if st.session_state.hasil:
        norm_a, hasil = st.session_state.hasil
        gejala_a = st.session_state.gejala_a

        st.header("2. Retrieve - Hasil Kemiripan")
        st.write(f"Kasus baru (A): {', '.join(gejala_a)}  |  "
                 f"||A|| = akar({len(gejala_a)}) = {norm_a:.4f}")
        st.table([{k: v for k, v in h.items() if k != "_nilai"} for h in hasil])

        st.header("3. Reuse - Diagnosis Awal")
        tertinggi = hasil[0]["_nilai"]
        if tertinggi == 0:
            st.error("Tidak ada kasus yang cocok (semua nilai 0). Perlu diperiksa pakar.")
        else:
            # kasus yang nilainya sama dengan nilai tertinggi (bisa lebih dari satu = seri)
            menang = [h for h in hasil if abs(h["_nilai"] - tertinggi) < 1e-9]
            if len(menang) > 1:
                st.warning("Hasil SERI antara: " +
                           ", ".join(f"{h['Kasus']} ({h['Penyakit']})" for h in menang))
            else:
                st.success(f"Paling mirip: {menang[0]['Kasus']} - {menang[0]['Penyakit']} "
                           f"({menang[0]['Persen']}%)")

        st.header("4. Revise & Retain")
        # Revise: pengguna/pakar memilih diagnosis akhir
        akhir = st.selectbox("Diagnosis akhir (Revise):", list(PENYAKIT),
                             format_func=lambda kode: f"{kode} - {PENYAKIT[kode]}")
        # Retain: simpan kasus baru ke memori
        if st.button("Simpan Kasus (Retain)"):
            jumlah_baru = len(st.session_state.kasus) - len(PENYAKIT)
            kode_baru = f"K{jumlah_baru + 1}"
            st.session_state.kasus.append(
                {"id": kode_baru, "penyakit": akhir, "gejala": list(gejala_a)})
            st.success(f"Kasus {kode_baru} tersimpan sebagai {PENYAKIT[akhir]}.")
