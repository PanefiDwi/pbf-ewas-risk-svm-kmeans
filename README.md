# Risk profiling of drug distribution reports: K-Means clusters, SVM and rule-based risk levels

Companion code of the manuscript *"Risk profiling of pharmaceutical distribution reports with K-Means and SVM (e-WAS)"* (Bit-Tech, manuscript C-4425).
One notebook, `risk_profiling_kmeans_svm.ipynb`, reproduces every table and figure of the article:

| Notebook section | Article item |
|---|---|
| 1 Data understanding | Table 1 (dataset, shelf-life status), destination mix |
| 2-3 Features, split, scaling | Table 2, Equations 1-3 |
| 4 Choosing k | Figure 2 (elbow, silhouette, Davies-Bouldin, mean rank) |
| 5-6 K-Means, profiles, PCA, risk rules | Table 3, Figure 3 (left) |
| 7 SVM | label reproduction, Figure 3 |
| 8 Expert validation (112 shipments) | Table 4, Figure 4, Equation 5 (weighted kappa), K1 sensitivity |
| 9 Internal evaluation | accuracy, macro P/R/F1, support vectors, train vs test |
| 10 Robustness | Table 5 (random, past-only frequency, no frequency, chronological, PBF-grouped, re-initialised K-Means) |
| 11 Baselines and disagreement analysis | Table 6 |
| 12 PBF aggregation | decision-unit illustration |
| 13 Limits | statements to repeat when reporting |

## Method in one paragraph
26 weighted, standardised features in 7 groups -> stratified 80/20 split (drug x destination type) -> K-Means on the training rows (k-means++, `n_init=10`) -> RBF-SVM learns the K-Means label -> the **risk level of each cluster (LOW / MEDIUM / HIGH) is given afterwards by explicit rules**, never typed in; a shipment-level rule (K1) may move HIGH to MEDIUM for an ordinary drug without an expiry problem and a normal quantity percentile. The 112 expert-rated shipments are used **only for validation**.

## Choice of k
`k` is chosen by the mean rank of **elbow, silhouette and Davies-Bouldin** (k >= 3). The Adjusted Rand Index (stability) is **not** used. On the e-WAS data this gives k = 4 (mean rank 3.00) ahead of k = 3 (3.33); the margin is small and the notebook prints it. Set `USE_STABILITY_CRITERION = True` in the settings cell to add the re-seeding stability criterion; k = 3 then ranks first. Whichever set is used must be stated in the article.

## How to run
```bash
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python make_demo_data.py                                   # SYNTHETIC data, only to see the notebook run
jupyter lab risk_profiling_kmeans_svm.ipynb
```
Without the confidential data the notebook runs automatically in **DEMO MODE** on `data/demo_dataset.csv` and `data/demo_expert_sheet.xlsx` (about 1 minute; fewer bootstrap and re-seeding repeats). **Demo numbers are meaningless; they only show that the code works.**

With the real data, put these two files in `data/` (they are not part of the repository):

* `data/data_jenis_sarana_bersih_outlier.csv`: cleaned e-WAS transactions. Required columns: `nama_pbf`, `nama_obat_jadi`, `kategori_obat` (Cefixime, Tuberculosis/TBC, Ketamine, Orlistat, Meropenem), `jenis_sarana`, `tujuan_penyaluran`, `tujuan_penyaluran_bersih`, `nama_kota_kab_tujuan`, `nama_provinsi_tujuan`, `alamat_tujuan`, `keterangan_validasi`, `satuan`, `kategori_satuan`, `jumlah_asli`, `jumlah_setelah_konversi`, `tanggal_penyaluran`, `tanggal_kedaluwarsa`, `no_faktur`.
* `data/expert_sheet.xlsx`: the expert rating sheet (sheet `Penilaian`, one row per shipment, ratings Rendah/Sedang/Tinggi).

The full run on 161,722 rows takes about 4 minutes on a laptop-class CPU (section 10 is the slowest part; set `RUN_ROBUSTNESS = False` to skip it).

## Reproducibility
`RANDOM_STATE = 23110` everywhere; the bootstrap draws (B = 5,000) are generated in a fixed order. Results are written to `results/tables` (CSV), `results/figures` (PNG) and `results/summary.json`; fitted objects to `artifacts/`. Library versions are recorded in `summary.json`.

## Confidentiality
The e-WAS records and the expert sheet are confidential. **Do not commit them.** `.gitignore` excludes `data/`, `results/`, `artifacts/` and all `.csv`/`.xlsx` files. Notebook outputs must be cleared before committing (`Kernel > Restart and clear outputs`); the notebook as delivered has no outputs. Tables that show PBF or recipient names are never printed; PBF are replaced by anonymous numbers.

## Limits
One expert, 112 shipments (8 MEDIUM); K1 was tuned on the same shipments; no cluster is MEDIUM (MEDIUM comes from K1); internal SVM accuracy measures reproduction of a constructed label, not risk validity; the clusters are weak (silhouette about 0.25). The output is a triage aid, not an enforcement decision. See section 13 of the notebook.
