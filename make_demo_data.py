"""Create a SYNTHETIC demo dataset and a synthetic expert sheet so the notebook can run end to end without the confidential e-WAS data.

The numbers produced from these files are meaningless: they only show that the code works and what the input columns look like.
Usage:  python make_demo_data.py            (writes data/demo_dataset.csv and data/demo_expert_sheet.xlsx)
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(23110)
N = 15_000
OUT = Path("data"); OUT.mkdir(exist_ok=True)

drug = rng.choice(["Cefixime", "TBC", "Ketamine", "Orlistat", "Meropenem"], N, p=[.42, .38, .08, .08, .04])
brand = {"Cefixime": "CEFIXIME BRAND", "TBC": "TB COMBINATION", "Ketamine": "KETAMINE BRAND", "Orlistat": "ORLISTAT BRAND", "Meropenem": "MEROPENEM BRAND"}
special = np.isin(drug, ["Ketamine", "Meropenem"])
sar = rng.choice(["Apotek", "Rumah Sakit", "Klinik", "PBF", "Puskesmas"], N, p=[.55, .30, .06, .06, .03])
sar = np.where(special & (rng.random(N) < .3), "Rumah Sakit", sar)

pbf = rng.choice([f"PBF DEMO {i:03d}" for i in range(1, 31)], N)
dest_id = rng.integers(1, 1500, N)
dest = np.array([f"{s.upper()} DEMO {i:04d}" for s, i in zip(sar, dest_id)], dtype=object)
head_office = rng.random(N) < .01
dest = np.where(head_office, "PT DEMO PUSAT GUDANG", dest)

ship = pd.to_datetime("2021-01-02") + pd.to_timedelta(rng.integers(0, 1900, N), "D")
months = rng.normal(20, 7, N)
months = np.where(rng.random(N) < .03, rng.uniform(-3, 6, N), months)               # some short-dated / expired
ed = ship + pd.to_timedelta((months * 30.44).round(), "D")
ed = pd.Series(ed)
ed[rng.random(N) < .03] = pd.NaT
bad = rng.choice(N, 20, replace=False); ed.iloc[bad] = pd.Timestamp("2071-01-01")

boxes = np.maximum(1, np.round(rng.lognormal(1.2, 1.0, N) * np.where(sar == "Apotek", 1.0, 1.8))).astype(int)
boxes = np.where(rng.random(N) < .01, boxes * 20, boxes)
satuan = np.where(special, "DUS, 1 VIAL 10 ML", np.where(drug == "Orlistat", "DUS, 3 STRIP", "DUS, 10 STRIP"))
city_missing = rng.random(N) < .35

df = pd.DataFrame({
    "jenis_transaksi": "Dalam Negeri", "tujuan_penyaluran": dest, "jenis_sarana": sar, "alamat_tujuan": np.where(rng.random(N) < .02, None, "DEMO STREET 1"),
    "nama_kota_kab_tujuan": np.where(city_missing, None, "KOTA DEMO"), "nama_provinsi_tujuan": np.where(city_missing, None, "PROVINSI DEMO"),
    "nama_zat_aktif": drug, "nama_obat_jadi": [brand[d] for d in drug], "nama_pbf": pbf, "provinsi": "Jawa Timur", "kabupaten_kota": "Kota Surabaya",
    "no_faktur": [f"INV-{x:010d}" for x in rng.choice(10**10, N, replace=False)], "tanggal_penyaluran": ship, "jumlah": boxes, "satuan": satuan, "kategori_satuan": "DUS",
    "tanggal_kedaluwarsa": ed, "jumlah_asli": boxes, "jumlah_setelah_konversi": boxes,
    "keterangan_validasi": np.where(rng.random(N) < .08, "Nomor faktur tidak valid (demo)", "Valid"),
    "kategori_obat": drug, "tujuan_penyaluran_bersih": dest,
})
df.to_csv(OUT / "demo_dataset.csv", index=False)

# ---- synthetic expert sheet (112 shipments, same layout as the real sheet; the ratings come from a simple noisy rule)
pick = rng.choice(N, 112, replace=False)
s = df.iloc[pick].reset_index(drop=True)
left = ((pd.to_datetime(s["tanggal_kedaluwarsa"]) - pd.to_datetime(s["tanggal_penyaluran"])).dt.days / 30.44)
big = s["jumlah_asli"] > s["jumlah_asli"].quantile(.85)
score = (left.fillna(12) < 6).astype(int) * 2 + (big & s["jenis_sarana"].isin(["Apotek", "Klinik"])).astype(int) * 1.5 + s["kategori_obat"].isin(["Ketamine", "Meropenem"]) * 0.7 + rng.normal(0, .5, 112)
label = np.select([score >= 1.4, score >= 0.7], ["Tinggi (demo)", "Sedang (demo)"], default="Rendah (demo)")
sheet = pd.DataFrame({
    "No": [f"TX-{i + 1:03d}" for i in range(112)], "Pengirim (PBF)": s["nama_pbf"], "Nama obat": s["nama_obat_jadi"], "Kelompok obat": s["kategori_obat"].replace({"TBC": "Tuberculosis"}),
    "Dikirim ke (jenis tempat)": s["jenis_sarana"], "Nama penerima": s["tujuan_penyaluran"], "Kota, provinsi tujuan": np.where(s["nama_kota_kab_tujuan"].isna(), "tidak tertulis", "KOTA DEMO, PROVINSI DEMO"),
    "Jumlah yang tertulis": s["jumlah_asli"].astype(str) + " " + s["satuan"], "Jumlah setelah disamakan satuannya": s["jumlah_setelah_konversi"].astype(str) + " DUS",
    "Jumlah ini lebih besar dari ... % pengiriman obat sejenis": 50, "Tanggal kirim": pd.to_datetime(s["tanggal_penyaluran"]).dt.strftime("%d-%m-%Y"),
    "Tanggal kedaluwarsa": pd.to_datetime(s["tanggal_kedaluwarsa"]).dt.strftime("%d-%m-%Y"), "Sisa masa simpan saat dikirim": left.round(1).astype(str) + " bulan",
    "No. faktur": s["no_faktur"], "NILAI ANDA: seberapa perlu diperiksa?": label, "ALASAN UTAMA": "demo", "Catatan (boleh dikosongkan)": None})
with pd.ExcelWriter(OUT / "demo_expert_sheet.xlsx") as w:
    sheet.to_excel(w, sheet_name="Penilaian", index=False)
print("Wrote", OUT / "demo_dataset.csv", "and", OUT / "demo_expert_sheet.xlsx", "| expert ratings:", pd.Series(label).str.split().str[0].value_counts().to_dict())
