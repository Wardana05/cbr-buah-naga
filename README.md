# CBR Buah Naga v4 

Diagnosa penyakit buah naga dengan Case-Based Reasoning + Cosine Similarity.
Tanpa database. Data: Pratama dkk. (2022), Jurnal Smart Teknologi 4(1), 77-82.

## Menjalankan
    pip install -r requirements.txt
    streamlit run app.py

## File
- data.py : data penyakit (P1-P7), gejala (G1-G22), basis kasus (1/0)
- app.py  : perhitungan CBR + tampilan

S(A,B) = (A.B) / (||A|| x ||B||)
