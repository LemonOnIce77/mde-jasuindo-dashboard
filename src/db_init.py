import sqlite3
import os
import random
from datetime import datetime, timedelta

DB_PATH = os.path.join("data", "jasuindo_oltp.db")

def init_database():
    os.makedirs("data", exist_ok=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Tabel Customer (Subbab 1.12.4.1)
    cursor.execute("""
    CREATE TABLE customer (
        id_customer VARCHAR(15) PRIMARY KEY,
        nama_customer VARCHAR(100) NOT NULL,
        alamat TEXT NOT NULL,
        kontak VARCHAR(25) NOT NULL,
        npwp VARCHAR(25)
    );
    """)

    # 2. Tabel Product (Subbab 1.12.4.2)
    cursor.execute("""
    CREATE TABLE product (
        id_product VARCHAR(15) PRIMARY KEY,
        nama_product VARCHAR(100) NOT NULL,
        kategori VARCHAR(50) NOT NULL,
        spesifikasi TEXT NOT NULL,
        harga_satuan DECIMAL(15,2) NOT NULL DEFAULT 0.00
    );
    """)

    # 3. Tabel Inventory (Subbab 1.12.4.4)
    cursor.execute("""
    CREATE TABLE inventory (
        id_barang VARCHAR(15) PRIMARY KEY,
        nama_barang VARCHAR(100) NOT NULL,
        jenis_barang VARCHAR(20) CHECK(jenis_barang IN ('Bahan_Baku', 'Produk_Jadi')) NOT NULL,
        jumlah_stok INT NOT NULL DEFAULT 0,
        satuan VARCHAR(20) NOT NULL
    );
    """)

    # 4. Tabel Sales Order (Subbab 1.12.4.3)
    cursor.execute("""
    CREATE TABLE sales_order (
        no_so VARCHAR(20) PRIMARY KEY,
        id_customer VARCHAR(15) NOT NULL,
        tanggal_so DATE NOT NULL,
        total_nilai DECIMAL(15,2) NOT NULL DEFAULT 0.00,
        status_so VARCHAR(20) CHECK(status_so IN ('Draft', 'Approved', 'In_Production', 'Delivered', 'Closed')) NOT NULL DEFAULT 'Draft',
        FOREIGN KEY (id_customer) REFERENCES customer(id_customer) ON UPDATE CASCADE ON DELETE RESTRICT
    );
    """)

    # 5. Tabel Work Order (Subbab 1.12.4.5)
    cursor.execute("""
    CREATE TABLE work_order (
        no_wo VARCHAR(20) PRIMARY KEY,
        no_so VARCHAR(20) NOT NULL,
        id_product VARCHAR(15) NOT NULL,
        id_barang VARCHAR(15) NOT NULL,
        jadwal_cetak DATE NOT NULL,
        qty_produksi INT NOT NULL,
        status_qc VARCHAR(15) CHECK(status_qc IN ('Pending', 'Pass', 'Rework')) NOT NULL DEFAULT 'Pending',
        FOREIGN KEY (no_so) REFERENCES sales_order(no_so) ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (id_product) REFERENCES product(id_product) ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (id_barang) REFERENCES inventory(id_barang) ON UPDATE CASCADE ON DELETE RESTRICT
    );
    """)

    # 6. Tabel Delivery (Subbab 1.12.4.6)
    cursor.execute("""
    CREATE TABLE delivery (
        no_sj VARCHAR(20) PRIMARY KEY,
        no_so VARCHAR(20) NOT NULL,
        tanggal_kirim DATE NOT NULL,
        alamat_tujuan TEXT NOT NULL,
        status_terima VARCHAR(15) CHECK(status_terima IN ('In_Transit', 'Received')) NOT NULL DEFAULT 'In_Transit',
        FOREIGN KEY (no_so) REFERENCES sales_order(no_so) ON UPDATE CASCADE ON DELETE RESTRICT
    );
    """)

    # 7. Tabel Invoice (Subbab 1.12.4.7)
    cursor.execute("""
    CREATE TABLE invoice (
        no_invoice VARCHAR(20) PRIMARY KEY,
        no_so VARCHAR(20) NOT NULL,
        no_sj VARCHAR(20) NOT NULL,
        nominal DECIMAL(15,2) NOT NULL,
        jatuh_tempo DATE NOT NULL,
        status_bayar VARCHAR(15) CHECK(status_bayar IN ('Unpaid', 'Partial', 'Paid')) NOT NULL DEFAULT 'Unpaid',
        FOREIGN KEY (no_so) REFERENCES sales_order(no_so) ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (no_sj) REFERENCES delivery(no_sj) ON UPDATE CASCADE ON DELETE RESTRICT
    );
    """)

    # 8. Tabel Payment (Subbab 1.15.4)
    cursor.execute("""
    CREATE TABLE payment (
        no_pembayaran VARCHAR(20) PRIMARY KEY,
        no_invoice VARCHAR(20) NOT NULL,
        tanggal_bayar DATE NOT NULL,
        nominal_bayar DECIMAL(15,2) NOT NULL,
        metode_bayar VARCHAR(20) CHECK(metode_bayar IN ('Transfer', 'Giro', 'Tunai')) NOT NULL,
        status_verifikasi VARCHAR(15) CHECK(status_verifikasi IN ('Pending', 'Verified', 'Rejected')) NOT NULL DEFAULT 'Pending',
        FOREIGN KEY (no_invoice) REFERENCES invoice(no_invoice) ON UPDATE CASCADE ON DELETE RESTRICT
    );
    """)

    # 9. Tabel Metadata DMS (Subbab 1.16.2)
    cursor.execute("""
    CREATE TABLE dms_document (
        id_doc VARCHAR(20) PRIMARY KEY,
        no_referensi VARCHAR(20) NOT NULL,
        jenis_dokumen VARCHAR(50) NOT NULL,
        document_owner VARCHAR(30) NOT NULL,
        klasifikasi VARCHAR(25) NOT NULL,
        versi VARCHAR(10) NOT NULL,
        status_approval VARCHAR(20) NOT NULL
    );
    """)

    # --- SEED DATA REALISTIS PT JASUINDO TIGA PERKASA TBK ---
    customers = [
        ("CUST-001", "PT Bank Pembangunan Daerah Jatim Tbk", "Jl. Basuki Rahmat No. 98-104, Surabaya", "031-5310090", "01.123.456.7-601.000"),
        ("CUST-002", "Kementerian Pendidikan Dasar dan Menengah", "Jl. Jenderal Sudirman, Senayan, Jakarta", "021-5711144", "00.111.222.3-012.000"),
        ("CUST-003", "PT Semen Indonesia (Persero) Tbk", "Jl. Veteran, Gresik, Jawa Timur", "031-3981732", "01.001.621.0-051.000"),
        ("CUST-004", "PT Unilever Indonesia Tbk", "BSD Green Office Park Kav. 3, Tangerang", "021-80827000", "01.001.662.4-092.000"),
        ("CUST-005", "Universitas Airlangga Surabaya", "Jl. Airlangga No. 4-6, Surabaya", "031-5914042", "00.456.789.1-606.000"),
        ("CUST-006", "PT Maspion Group", "Jl. Kembang Jepun No. 38-40, Surabaya", "031-3531445", "01.333.444.5-609.000"),
        ("CUST-007", "  PT Bank Jatim Cabang Sidoarjo  ", "Jl. Ahmad Yani No. 25, Sidoarjo", "", "01.123.456.7-601.000"),
        ("CUST-008", "PT Santos Jaya Abadi", "Jl. Raya Gilang No. 159, Taman, Sidoarjo", "031-7882345", "01.555.666.7-617.000")
    ]
    cursor.executemany("INSERT INTO customer VALUES (?,?,?,?,?)", customers)

    products = [
        ("PROD-001", "Buku Laporan Tahunan Korporat (Annual Report)", "Dokumen bisnis", "Art Paper 150gsm, Hardcover Spot UV, Binding Jahit Benang", 85000.00),
        ("PROD-002", "Katalog Produk & Company Profile", "Produk promosi", "Art Carton 260gsm, Laminasi Doff, Full Color CMYK", 25000.00),
        ("PROD-003", "Formulir Bisnis Continuous Form 3-Ply", "Dokumen bisnis", "NCR Paper 55gsm, Perforasi Presisi, Nomorator", 125000.00),
        ("PROD-004", "Brosur & Flyer Promosi Retail", "Produk promosi", "Art Paper 120gsm, Lipat 3, Cetak Offset 2 Sisi", 3500.00),
        ("PROD-005", "Kemasan Lipat Komersial (Folding Carton)", "Percetakan komersial lainnya", "Ivory 310gsm, Die-cut, Emboss & Hot Foil", 6500.00),
        ("PROD-006", "Kalender Meja & Dinding Eksekutif", "Produk promosi", "Art Carton 230gsm, Spiral Kawat, Dudukan Linen", 32000.00)
    ]
    cursor.executemany("INSERT INTO product VALUES (?,?,?,?,?)", products)

    inventories = [
        ("INV-001", "Kertas Art Paper 150gsm Plano", "Bahan_Baku", 450, "Rim"),
        ("INV-002", "Kertas Art Carton 260gsm Plano", "Bahan_Baku", 320, "Rim"),
        ("INV-003", "Kertas NCR 3-Ply Roll", "Bahan_Baku", 85, "Rim"),
        ("INV-004", "Tinta Cetak Offset CMYK Set", "Bahan_Baku", 140, "Kotak"),
        ("INV-005", "Kertas Ivory 310gsm", "Bahan_Baku", 18, "Rim"),
        ("INV-006", "Stok Buku Laporan Tahunan Jadi", "Produk_Jadi", 1200, "Buah"),
        ("INV-007", "Stok Kalender Eksekutif Jadi", "Produk_Jadi", 3500, "Buah")
    ]
    cursor.executemany("INSERT INTO inventory VALUES (?,?,?,?,?)", inventories)

    random.seed(42)
    base_date = datetime(2026, 1, 5)

    for i in range(1, 46):
        no_so = f"SO-2026-{i:04d}"
        cust = random.choice(customers[:6] + [customers[7]])
        prod = random.choice(products)
        inv = random.choice(inventories[:5])

        tgl_so = base_date + timedelta(days=i * 7 + random.randint(0, 3))
        qty = random.choice([500, 1000, 2000, 3000, 5000, 10000])
        total_nilai = qty * prod[4]

        if i <= 30:
            st_so = random.choice(['Delivered', 'Closed'])
        elif i <= 38:
            st_so = 'In_Production'
        elif i <= 42:
            st_so = 'Approved'
        else:
            st_so = 'Draft'

        cursor.execute(
            "INSERT INTO sales_order VALUES (?,?,?,?,?)",
            (no_so, cust[0], tgl_so.strftime("%Y-%m-%d"), total_nilai, st_so)
        )

        cursor.execute(
            "INSERT INTO dms_document VALUES (?,?,?,?,?,?,?)",
            (f"DOC-PO-{i:04d}", no_so, "Purchase Order Pelanggan", "Sales", "Confidential", "v1.0", "Approved")
        )
        cursor.execute(
            "INSERT INTO dms_document VALUES (?,?,?,?,?,?,?)",
            (f"DOC-DSN-{i:04d}", no_so, "File Desain Produk", "PPIC/Produksi", "Restricted", "v1.2" if i % 5 == 0 else "v1.0", "Approved")
        )

        if st_so != 'Draft':
            no_wo = f"WO-2026-{i:04d}"
            jadwal = tgl_so + timedelta(days=4)
            if st_so == 'Approved':
                st_qc = 'Pending'
            elif st_so == 'In_Production':
                st_qc = random.choice(['Pending', 'Rework', 'Pass'])
            else:
                st_qc = 'Rework' if i % 9 == 0 else 'Pass'

            cursor.execute(
                "INSERT INTO work_order VALUES (?,?,?,?,?,?,?)",
                (no_wo, no_so, prod[0], inv[0], jadwal.strftime("%Y-%m-%d"), qty, st_qc)
            )

        if st_so in ['Delivered', 'Closed']:
            no_sj = f"SJ-2026-{i:04d}"
            tgl_kirim = tgl_so + timedelta(days=random.randint(8, 14))
            st_terima = 'Received' if st_so == 'Closed' or i % 4 != 0 else 'In_Transit'

            cursor.execute(
                "INSERT INTO delivery VALUES (?,?,?,?,?)",
                (no_sj, no_so, tgl_kirim.strftime("%Y-%m-%d"), cust[2], st_terima)
            )
            cursor.execute(
                "INSERT INTO dms_document VALUES (?,?,?,?,?,?,?)",
                (f"DOC-SJ-{i:04d}", no_sj, "Surat Jalan", "Distribusi", "Internal", "v1.0", "Verified" if st_terima == 'Received' else "Active")
            )

            no_inv = f"INV-2026-{i:04d}"
            jatuh_tempo = tgl_kirim + timedelta(days=30)
            if st_so == 'Closed':
                st_bayar = 'Paid'
            elif i % 3 == 0:
                st_bayar = 'Partial'
            else:
                st_bayar = 'Unpaid'

            cursor.execute(
                "INSERT INTO invoice VALUES (?,?,?,?,?,?)",
                (no_inv, no_so, no_sj, total_nilai, jatuh_tempo.strftime("%Y-%m-%d"), st_bayar)
            )

            if st_bayar in ['Paid', 'Partial']:
                no_pay = f"PAY-2026-{i:04d}"
                tgl_bayar = tgl_kirim + timedelta(days=random.randint(5, 25))
                nom_bayar = total_nilai if st_bayar == 'Paid' else total_nilai * 0.5
                st_verif = 'Verified' if st_bayar == 'Paid' else random.choice(['Verified', 'Pending'])
                cursor.execute(
                    "INSERT INTO payment VALUES (?,?,?,?,?,?)",
                    (no_pay, no_inv, tgl_bayar.strftime("%Y-%m-%d"), nom_bayar, random.choice(['Transfer', 'Giro']), st_verif)
                )

    conn.commit()
    conn.close()
    print(f"Database OLTP berhasil dibuat di {DB_PATH}")

if __name__ == "__main__":
    init_database()