from importlib import import_module

import pandas as pd
import streamlit as st

px = import_module("plotly.express")
go = import_module("plotly.graph_objects")

from src.etl_pipeline import load_warehouse_data
from src.rbac_config import ROLES

# ==============================================================================
# KONFIGURASI
# ==============================================================================
st.set_page_config(
    page_title="Enterprise Data Dashboard | PT Jasuindo Tiga Perkasa Tbk",
    layout="wide",
    initial_sidebar_state="expanded",
)

PALETTE = {
    "navy": "#1B365D", "steel": "#4A6FA5", "sky": "#9FB6CD", "slate": "#64748B",
    "teal": "#2E6F73", "amber": "#B45309", "crimson": "#991B1B",
    "border": "#DCDFE4", "grid": "#EBECF0", "ink": "#172B4D",
}
STATUS_SO = ["Draft", "Approved", "In_Production", "Delivered", "Closed"]
STATUS_SO_COLOR = {
    "Draft": "#CBD5E1", "Approved": "#9FB6CD", "In_Production": "#6B8CAE",
    "Delivered": "#3A608F", "Closed": "#1B365D",
}
QC_COLOR = {"Pass": PALETTE["teal"], "Rework": PALETTE["crimson"], "Pending": "#94A3B8"}
TONE = {
    "good": ["Pass", "Received", "Paid", "Closed", "Delivered", "Verified"],
    "warn": ["Pending", "In_Transit", "Partial", "Approved", "In_Production", "Draft"],
    "bad": ["Rework", "Unpaid", "Rejected"],
}
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
PLOT_FONT = "Source Sans Pro, Source Sans 3, Source Sans, Segoe UI, Arial, sans-serif"

st.markdown("""
<style>
    :root {color-scheme: light;}
    .stApp {background-color: #F4F6FA;}
    [data-testid="stHeader"] {background: transparent;}
    .block-container {padding-top: 3.2rem; padding-bottom: 2rem; max-width: 1600px;}
    [data-testid="stAppDeployButton"], .stDeployButton, #MainMenu, footer {display: none !important;}

    /* Sidebar (lebar tetap hanya di desktop) */
    [data-testid="stSidebar"] {background: #FFFFFF; border-right: 1px solid #DCDFE4;}
    @media (min-width: 992px) {
        [data-testid="stSidebar"][aria-expanded="true"] {min-width: 320px; max-width: 320px;}
    }

    /* Header */
    .hdr {display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end;
          gap: .6rem; border-bottom: 1px solid #DCDFE4; padding-bottom: .8rem; margin-bottom: 1rem;}
    .main-header {font-size: 1.55rem; font-weight: 700; color: #172B4D; letter-spacing: -0.02em; line-height: 1.2;}
    .sub-header {font-size: .88rem; color: #5E6C84; margin-top: .2rem;}
    .role-pill {background: #E8EEF6; color: #1B365D; border: 1px solid #C9D6E8; border-radius: 999px;
                padding: 5px 14px; font-size: .8rem; font-weight: 600; white-space: nowrap;}

    /* Judul seksi */
    .section-title {font-size: .98rem; font-weight: 700; color: #172B4D; margin: .25rem 0 .5rem 0;
                    padding-left: .6rem; border-left: 4px solid #4A6FA5; line-height: 1.3;}

    /* Kartu pembungkus grafik */
    [class*="st-key-card_"] {background: #FFFFFF; border: 1px solid #DCDFE4; border-radius: 10px;
                             padding: .8rem 1rem .5rem 1rem;}

    /* Kartu KPI (tinggi seragam) */
    .kpi-card {background: #fff; border: 1px solid #DCDFE4; border-left: 4px solid #1B365D;
               border-radius: 10px; padding: 14px 18px; height: 150px; overflow: hidden;
               display: flex; flex-direction: column; justify-content: space-between;}
    .kpi-card.locked {background: #F8FAFC; border-left-color: #CBD5E1;}
    .kpi-label {font-size: .72rem; font-weight: 600; letter-spacing: .05em; text-transform: uppercase; color: #5E6C84;}
    .kpi-value {font-size: clamp(1.25rem, 1.8vw, 1.75rem); font-weight: 700; color: #172B4D;
                line-height: 1.2; white-space: nowrap;}
    .kpi-card.locked .kpi-value {font-size: 1.05rem; color: #94A3B8;}
    .kpi-foot {display: flex; flex-direction: column; gap: 4px; align-items: flex-start;}
    .kpi-sub {font-size: .74rem; color: #64748B; line-height: 1.3;}
    .chip {display: inline-block; font-size: .75rem; font-weight: 600; padding: 2px 10px;
           border-radius: 8px; line-height: 1.4;}
    .chip-good {background: #E1F0EF; color: #1F5A5E;}
    .chip-warn {background: #FBEBD5; color: #8A4208;}
    .chip-bad {background: #F8E1E1; color: #7F1D1D;}
    .chip-neutral {background: #E8EEF6; color: #34517A;}

    /* Alur lineage (responsif) */
    .flow {display: grid; grid-template-columns: repeat(5, 1fr); gap: 18px; margin: .6rem 0 1rem 0;}
    .step {position: relative; background: #fff; border: 1px solid #DCDFE4; border-top: 4px solid #4A6FA5;
           border-radius: 10px; padding: 12px 14px; min-width: 0;}
    .step:not(:last-child)::after {content: "›"; position: absolute; right: -14px; top: 50%;
           transform: translateY(-50%); color: #94A3B8; font-size: 1.6rem; line-height: 1;}
    .step.locked {background: #F8FAFC; border-top-color: #CBD5E1;}
    .step-no {font-size: .7rem; font-weight: 700; color: #4A6FA5; letter-spacing: .06em;}
    .step-title {font-size: .88rem; font-weight: 700; color: #172B4D; margin-bottom: 4px;}
    .step-id {font-size: .84rem; font-weight: 600; color: #1B365D; word-break: break-all;}
    .step-detail {font-size: .78rem; color: #5E6C84; margin-top: 6px;}
    .badge {display: inline-block; font-size: .72rem; font-weight: 700; padding: 2px 9px;
            border-radius: 4px; margin-top: 6px;}
    .badge-good {background: #E1F0EF; color: #1F5A5E;}
    .badge-warn {background: #FBEBD5; color: #8A4208;}
    .badge-bad {background: #F8E1E1; color: #7F1D1D;}
    .badge-neutral {background: #EEF1F5; color: #64748B;}
    @media (max-width: 1100px) {
        .flow {grid-template-columns: repeat(2, 1fr);}
        .step:not(:last-child)::after {display: none;}
    }
    @media (max-width: 640px) {.flow {grid-template-columns: 1fr;}}

    /* Tab */
    .stTabs [data-baseweb="tab-list"] {gap: 8px; border-bottom: 1px solid #DCDFE4;}
    .stTabs [data-baseweb="tab"] {padding: 8px 16px; font-weight: 500; color: #5E6C84;}
    .stTabs [aria-selected="true"] {color: #1B365D !important; font-weight: 700 !important;}
</style>
""", unsafe_allow_html=True)


# ==============================================================================
# HELPER
# ==============================================================================
def fmt_num(x, dec=0):
    """Format angka gaya Indonesia: 1.234,56"""
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def rupiah(x):
    if x >= 1e12:
        return f"Rp {fmt_num(x / 1e12, 2)} Triliun"
    if x >= 1e9:
        return f"Rp {fmt_num(x / 1e9, 2)} Miliar"
    if x >= 1e6:
        return f"Rp {fmt_num(x / 1e6, 1)} Juta"
    return f"Rp {fmt_num(x)}"


def fdate(x):
    try:
        t = pd.to_datetime(x)
        return f"{t.day:02d} {BULAN[t.month - 1]} {t.year}"
    except Exception:
        return str(x)


def short(s, n=32):
    s = str(s)
    return s if len(s) <= n else s[: n - 1] + "…"


def tone_of(status):
    for tone, values in TONE.items():
        if status in values:
            return tone
    return "neutral"


def section(title):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


_card_counter = 0


def card():
    """Wadah putih bergaya kartu untuk membungkus satu grafik."""
    global _card_counter
    _card_counter += 1
    return st.container(key=f"card_{_card_counter}")


def kpi_card(label, value, chip, tone="neutral", sub="", locked=False):
    cls = "kpi-card locked" if locked else "kpi-card"
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f'<div class="{cls}"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-foot"><span class="chip chip-{tone}">{chip}</span>{sub_html}</div></div>',
        unsafe_allow_html=True,
    )


def style_fig(fig, height=320, legend="bottom"):
    fig.update_layout(
        height=height,
        # Hindari drag yang tidak sengaja mengubah skala diagram.
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF",
        font=dict(family=PLOT_FONT, size=12, color=PALETTE["ink"]),
        margin=dict(l=8, r=8, t=8, b=8),
        hoverlabel=dict(bgcolor="white", font_size=12),
        legend=dict(orientation="h", y=-0.25, x=0, title=None) if legend == "bottom"
        else dict(orientation="v", y=0.5, x=1.0, title=None),
    )
    fig.update_xaxes(showgrid=False, linecolor=PALETTE["border"], automargin=True)
    fig.update_yaxes(gridcolor=PALETTE["grid"], linecolor=PALETTE["border"], zeroline=False, automargin=True)
    return fig


def plot(fig):
    st.plotly_chart(
        fig,
        width="stretch",
        theme=None,
        config={"displayModeBar": False, "scrollZoom": False, "doubleClick": False},
    )


# ==============================================================================
# LOAD DATA
# ==============================================================================
@st.cache_data(ttl=300, show_spinner="Memuat data dari layer analitik...")
def get_data():
    return load_warehouse_data()


data = get_data()
df_cust = data["customer"].copy()
df_prod = data["product"].copy()
df_inv = data["inventory"].copy()
df_so = data["sales_order"].copy()
df_wo = data["work_order"].copy()
df_del = data["delivery"].copy()
df_invoice = data["invoice"].copy()
df_pay = data["payment"].copy()
df_dms = data["dms"].copy()
df_etl = data["etl_logs"].copy()
df_dq = data["dq_metrics"].copy()

df_so["tanggal_so"] = pd.to_datetime(df_so["tanggal_so"])
df_invoice["jatuh_tempo"] = pd.to_datetime(df_invoice["jatuh_tempo"])

# ==============================================================================
# SIDEBAR
# ==============================================================================
with st.sidebar:
    st.markdown("### PT Jasuindo Tiga Perkasa Tbk")
    st.caption("Enterprise Data Architecture (JTPE) — Commercial Printing")
    st.divider()

    st.markdown("**Kontrol Akses Peran (RBAC)**")
    selected_role_label = st.selectbox("Peran Aktif:", options=list(ROLES.keys()), index=0)
    role_info = ROLES[selected_role_label]
    st.caption(f"Kode Peran: `{role_info['code']}` | Clearance: {role_info['clearance']}")

    st.divider()
    st.markdown("**Filter Parameter Analitik**")

    status_filter = st.multiselect("Status Sales Order:", options=STATUS_SO, default=STATUS_SO)

    kategori_all = sorted(df_prod["kategori"].unique().tolist())
    kategori_filter = st.multiselect("Kategori Produk Cetak:", options=kategori_all, default=kategori_all)

    min_d, max_d = df_so["tanggal_so"].min().date(), df_so["tanggal_so"].max().date()
    periode = st.date_input("Periode Sales Order:", value=(min_d, max_d), min_value=min_d, max_value=max_d)
    start_d, end_d = periode if isinstance(periode, tuple) and len(periode) == 2 else (min_d, max_d)

    st.caption("Filter kategori diterapkan melalui Work Order → Product. "
               "Seluruh KPI, Delivery, Invoice, dan Payment mengikuti Sales Order yang terfilter.")


def can_read(obj):
    """Cek hak baca peran aktif pada objek data (sesuai matriks RBAC 1.14.2)."""
    perm = role_info["permissions"].get(obj)
    if perm is None:
        return True
    return "R" in str(perm).upper()


def locked_notice(obj):
    st.info(f"Akses dibatasi: peran {role_info['code']} tidak memiliki hak baca pada data {obj}.")


# ==============================================================================
# PIPELINE FILTER
# ==============================================================================
wo_cat = df_wo.merge(df_prod[["id_product", "nama_product", "kategori"]], on="id_product", how="left")

df_so_f = df_so[
    df_so["status_so"].isin(status_filter)
    & df_so["tanggal_so"].dt.date.between(start_d, end_d)
]
if set(kategori_filter) != set(kategori_all):
    so_in_cat = wo_cat.loc[wo_cat["kategori"].isin(kategori_filter), "no_so"].unique()
    df_so_f = df_so_f[df_so_f["no_so"].isin(so_in_cat)]

no_so_f = set(df_so_f["no_so"])
df_wo_f = wo_cat[wo_cat["no_so"].isin(no_so_f) & wo_cat["kategori"].isin(kategori_filter)]
df_del_f = df_del[df_del["no_so"].isin(no_so_f)]
df_inv_f = df_invoice[df_invoice["no_so"].isin(no_so_f)]
df_pay_f = df_pay[df_pay["no_invoice"].isin(df_inv_f["no_invoice"])]

# ==============================================================================
# HEADER
# ==============================================================================
st.markdown(
    f"""<div class="hdr"><div>
<div class="main-header">Enterprise Data & BI Dashboard — Order-to-Delivery</div>
<div class="sub-header">Arsitektur Data To-Be Lini Bisnis Commercial Printing | PT Jasuindo Tiga Perkasa Tbk</div>
</div><div class="role-pill">Peran aktif: {role_info['code']} · {role_info['clearance']}</div></div>""",
    unsafe_allow_html=True,
)

if df_so_f.empty:
    st.warning("Tidak ada Sales Order yang cocok dengan filter saat ini. Ubah filter di sidebar.")
    st.stop()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Executive BI & KPI",
    "Order-to-Delivery & Lineage",
    "Master Data (MDM) & DMS",
    "ETL Pipeline & Data Quality",
    "Data Governance & RBAC",
])


# ==============================================================================
# FUNGSI GRAFIK
# ==============================================================================
def chart_trend(df):
    m = (df.assign(bulan=df["tanggal_so"].dt.to_period("M").dt.to_timestamp())
           .groupby("bulan", as_index=False)
           .agg(nilai=("total_nilai", "sum"), jumlah=("no_so", "count")))
    m["label"] = m["bulan"].apply(lambda d: f"{BULAN[d.month - 1]} {d.year}")
    fig = go.Figure(go.Scatter(
        x=m["bulan"], y=m["nilai"] / 1e9, mode="lines+markers",
        line=dict(color=PALETTE["navy"], width=3, shape="spline"),
        marker=dict(size=8, color=PALETTE["navy"], line=dict(color="white", width=2)),
        fill="tozeroy", fillcolor="rgba(27,54,93,.08)",
        customdata=m[["jumlah", "label"]].values.tolist(),
        hovertemplate="<b>%{customdata[1]}</b><br>Nilai: Rp %{y:.2f} Miliar<br>Jumlah SO: %{customdata[0]}<extra></extra>",
        showlegend=False,
    ))
    fig.update_xaxes(tickmode="array", tickvals=m["bulan"], ticktext=m["label"], title=None)
    fig.update_yaxes(title="Nilai Pesanan (Miliar Rp)", tickformat=".1f")
    return style_fig(fig, 330)


def chart_status(df):
    c = df["status_so"].value_counts().reindex(STATUS_SO, fill_value=0)
    c = c[c > 0].reset_index()
    c.columns = ["status", "jumlah"]
    fig = go.Figure(go.Pie(
        labels=c["status"].str.replace("_", " "), values=c["jumlah"], hole=0.62, sort=False,
        marker=dict(colors=[STATUS_SO_COLOR[s] for s in c["status"]], line=dict(color="white", width=2)),
        textinfo="percent", textfont=dict(color="white", size=12),
        hovertemplate="%{label}: %{value} SO (%{percent})<extra></extra>",
    ))
    fig.add_annotation(text=f"<b>{int(c['jumlah'].sum())}</b><br>Sales Order", showarrow=False,
                       font=dict(size=15, color=PALETTE["ink"]))
    return style_fig(fig, 330, legend="right")


def chart_qty_qc(df):
    g = df.groupby(["nama_product", "status_qc"], as_index=False)["qty_produksi"].sum()
    order = g.groupby("nama_product")["qty_produksi"].sum().sort_values().index.tolist()
    g["label"] = g["nama_product"].map(lambda s: short(s, 30))
    fig = px.bar(g, x="qty_produksi", y="label", color="status_qc", orientation="h",
                 color_discrete_map=QC_COLOR, hover_name="nama_product",
                 category_orders={"label": [short(o, 30) for o in order]},
                 labels={"qty_produksi": "Qty Produksi", "label": "", "status_qc": "Status QC"})
    fig.update_xaxes(title="Kuantitas Cetak (qty_produksi)")
    fig.update_yaxes(title=None)
    return style_fig(fig, 340)


def chart_inventory(df):
    d = df.sort_values("jumlah_stok").copy()
    d["label"] = d["nama_barang"].map(lambda s: short(s, 30))
    fig = px.bar(d, x="jumlah_stok", y="label", color="jenis_barang", orientation="h",
                 hover_name="nama_barang",
                 color_discrete_map={"Bahan_Baku": PALETTE["navy"], "Produk_Jadi": PALETTE["teal"]},
                 category_orders={"label": d["label"].tolist()},
                 labels={"jumlah_stok": "Jumlah Stok", "label": "", "jenis_barang": "Klasifikasi"})
    fig.update_yaxes(title=None)
    return style_fig(fig, 340)


def chart_top_customer(df_so_x, n=5):
    d = (df_so_x.merge(df_cust[["id_customer", "nama_customer_clean"]], on="id_customer", how="left")
                .groupby("nama_customer_clean", as_index=False)["total_nilai"].sum()
                .nlargest(n, "total_nilai").sort_values("total_nilai"))
    d["miliar"] = d["total_nilai"] / 1e9
    d["label"] = d["nama_customer_clean"].map(lambda s: short(s, 22))
    fig = px.bar(d, x="miliar", y="label", orientation="h", text="miliar", hover_name="nama_customer_clean",
                 color_discrete_sequence=[PALETTE["steel"]])
    fig.update_traces(texttemplate="%{text:.2f} M", textposition="outside", cliponaxis=False)
    fig.update_xaxes(title="Nilai SO (Miliar Rp)")
    fig.update_yaxes(title=None)
    return style_fig(fig, 300)


def chart_invoice_status(df):
    c = df["status_bayar"].value_counts().reindex(["Paid", "Partial", "Unpaid"], fill_value=0).reset_index()
    c.columns = ["status", "jumlah"]
    fig = px.bar(c, x="status", y="jumlah", text="jumlah", color="status",
                 color_discrete_map={"Paid": PALETTE["teal"], "Partial": PALETTE["amber"], "Unpaid": PALETTE["crimson"]})
    fig.update_traces(textposition="outside")
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="Jumlah Invoice")
    return style_fig(fig, 300)


def chart_aging(df):
    today = pd.Timestamp.today().normalize()
    d = df[df["status_bayar"] != "Paid"].copy()
    d["telat"] = (today - d["jatuh_tempo"]).dt.days
    labels = ["Belum jatuh tempo", "1–30 hari", "31–60 hari", "> 60 hari"]
    d["bucket"] = pd.cut(d["telat"], bins=[-10**7, 0, 30, 60, 10**7], labels=labels)
    c = d.groupby("bucket", observed=False)["nominal"].sum().reindex(labels).fillna(0).reset_index()
    c["juta"] = c["nominal"] / 1e6
    fig = px.bar(c, x="bucket", y="juta", text="juta", color="bucket",
                 color_discrete_sequence=[PALETTE["teal"], "#CA8A04", PALETTE["amber"], PALETTE["crimson"]])
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title=None, tickangle=-20)
    fig.update_yaxes(title="Piutang (Juta Rp)")
    return style_fig(fig, 300)


# ==============================================================================
# TAB 1: EXECUTIVE BI & KPI
# ==============================================================================
with tab1:
    total_revenue = df_so_f["total_nilai"].sum()
    total_orders = len(df_so_f)

    qc_done = df_wo_f[df_wo_f["status_qc"].isin(["Pass", "Rework"])]
    qc_pass_rate = qc_done["status_qc"].eq("Pass").mean() * 100 if len(qc_done) else 0.0
    n_rework = int(df_wo_f["status_qc"].eq("Rework").sum())

    n_del = len(df_del_f)
    del_received = int(df_del_f["status_terima"].eq("Received").sum())
    del_rate = del_received / n_del * 100 if n_del else 0.0

    verified_paid = df_pay_f.loc[df_pay_f["status_verifikasi"] == "Verified", "nominal_bayar"].sum()
    total_invoiced = df_inv_f["nominal"].sum()
    coll_rate = verified_paid / total_invoiced * 100 if total_invoiced else 0.0

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        if can_read("Sales Order"):
            kpi_card("Total Nilai Sales Order", rupiah(total_revenue), f"{total_orders} Sales Order",
                     sub="Sesuai filter yang aktif")
        else:
            kpi_card("Total Nilai Sales Order", "Akses dibatasi", f"Peran {role_info['code']}", locked=True)
    with k2:
        if can_read("Work Order"):
            kpi_card("QC Pass Rate (Produksi)", f"{fmt_num(qc_pass_rate, 1)}%",
                     f"{n_rework} WO Rework", "bad" if n_rework else "good",
                     sub=f"Dari {len(qc_done)} WO yang sudah melalui QC")
        else:
            kpi_card("QC Pass Rate (Produksi)", "Akses dibatasi", f"Peran {role_info['code']}", locked=True)
    with k3:
        if can_read("Delivery"):
            kpi_card("Tingkat Penerimaan Barang", f"{fmt_num(del_rate, 1)}%",
                     f"{del_received}/{n_del} Received", "good" if del_rate >= 90 else "warn",
                     sub="Surat Jalan berstatus Received")
        else:
            kpi_card("Tingkat Penerimaan Barang", "Akses dibatasi", f"Peran {role_info['code']}", locked=True)
    with k4:
        if can_read("Invoice"):
            kpi_card("Pembayaran Terverifikasi", rupiah(verified_paid),
                     f"Collection rate {fmt_num(coll_rate, 1)}%", "good" if coll_rate >= 80 else "warn",
                     sub=f"Dari total tagihan {rupiah(total_invoiced)}")
        else:
            kpi_card("Pembayaran Terverifikasi", "Akses dibatasi", f"Peran {role_info['code']}", locked=True)

    st.write("")

    # Baris 2: tren + distribusi status
    c_left, c_right = st.columns([3, 2])
    with c_left:
        with card():
            section("Tren Nilai Pesanan Bulanan (Fact_Sales_Order)")
            plot(chart_trend(df_so_f)) if can_read("Sales Order") else locked_notice("Sales Order")
    with c_right:
        with card():
            section("Distribusi Status Sales Order")
            plot(chart_status(df_so_f)) if can_read("Sales Order") else locked_notice("Sales Order")

    # Baris 3: produksi + inventory
    c_a, c_b = st.columns(2)
    with c_a:
        with card():
            section("Kuantitas Cetak per Produk & Status QC (Fact_Production_QC)")
            if not can_read("Work Order"):
                locked_notice("Work Order")
            elif df_wo_f.empty:
                st.info("Belum ada Work Order pada filter ini.")
            else:
                plot(chart_qty_qc(df_wo_f))
    with c_b:
        with card():
            section("Posisi Stok Gudang (Fact_Inventory_Movement)")
            plot(chart_inventory(df_inv)) if can_read("Inventory") else locked_notice("Inventory")

    # Baris 4: pelanggan + penagihan (3 kolom setara)
    c_c, c_d, c_e = st.columns(3)
    with c_c:
        with card():
            section("Top 5 Pelanggan (Nilai SO)")
            plot(chart_top_customer(df_so_f)) if can_read("Sales Order") else locked_notice("Sales Order")
    with c_d:
        with card():
            section("Status Pelunasan Invoice")
            if not can_read("Invoice"):
                locked_notice("Invoice")
            elif df_inv_f.empty:
                st.info("Belum ada Invoice pada filter ini.")
            else:
                plot(chart_invoice_status(df_inv_f))
    with c_e:
        with card():
            section("Aging Piutang berdasarkan Jatuh Tempo")
            if not can_read("Invoice"):
                locked_notice("Invoice")
            elif df_inv_f.empty:
                st.info("Belum ada Invoice pada filter ini.")
            else:
                plot(chart_aging(df_inv_f))

# ==============================================================================
# TAB 2: ORDER-TO-DELIVERY & LINEAGE
# ==============================================================================
with tab2:
    section("Penelusuran End-to-End Transaksi & Dokumen (Data Lineage)")
    st.caption("Keterkaitan relasional: Sales Order → Work Order → Delivery → Invoice → Payment → Arsip DMS.")

    selected_so = st.selectbox("Pilih Nomor Sales Order (no_so):", df_so_f["no_so"].tolist())

    so_row = df_so[df_so["no_so"] == selected_so].iloc[0]
    cust_row = df_cust[df_cust["id_customer"] == so_row["id_customer"]].iloc[0]
    wo_rows = df_wo[df_wo["no_so"] == selected_so]
    del_rows = df_del[df_del["no_so"] == selected_so]
    inv_rows = df_invoice[df_invoice["no_so"] == selected_so]
    pay_rows = df_pay[df_pay["no_invoice"].isin(inv_rows["no_invoice"])]

    def step(no, title, obj, ident, status, detail):
        if obj is not None and not can_read(obj):
            return (f'<div class="step locked"><div class="step-no">TAHAP {no}</div>'
                    f'<div class="step-title">{title}</div><div class="step-id">—</div>'
                    f'<span class="badge badge-neutral">Akses dibatasi</span></div>')
        return (f'<div class="step"><div class="step-no">TAHAP {no}</div>'
                f'<div class="step-title">{title}</div><div class="step-id">{ident}</div>'
                f'<span class="badge badge-{tone_of(status)}">{status}</span>'
                f'<div class="step-detail">{detail}</div></div>')

    def extra(rows):
        return f" (+{len(rows) - 1} lainnya)" if len(rows) > 1 else ""

    steps = [step(1, "Sales Order", "Sales Order", so_row["no_so"], so_row["status_so"],
                  rupiah(so_row["total_nilai"]))]

    if not wo_rows.empty:
        w = wo_rows.iloc[0]
        steps.append(step(2, "Work Order & QC", "Work Order", w["no_wo"], w["status_qc"],
                          f"Qty {fmt_num(w['qty_produksi'])}{extra(wo_rows)}"))
    else:
        steps.append(step(2, "Work Order & QC", "Work Order", "Belum ada WO", "Pending", "Belum diterbitkan"))

    if not del_rows.empty:
        d = del_rows.iloc[0]
        steps.append(step(3, "Distribusi (Surat Jalan)", "Delivery", d["no_sj"], d["status_terima"],
                          f"Kirim {fdate(d['tanggal_kirim'])}{extra(del_rows)}"))
    else:
        steps.append(step(3, "Distribusi (Surat Jalan)", "Delivery", "Belum ada SJ", "Pending", "Belum dikirim"))

    if not inv_rows.empty:
        iv = inv_rows.iloc[0]
        steps.append(step(4, "Penagihan (Invoice)", "Invoice", iv["no_invoice"], iv["status_bayar"],
                          f"Tempo {fdate(iv['jatuh_tempo'])}{extra(inv_rows)}"))
    else:
        steps.append(step(4, "Penagihan (Invoice)", "Invoice", "Belum ada invoice", "Pending", "Belum ditagihkan"))

    nm = str(cust_row["nama_customer_clean"])
    steps.append(step(5, "Pelanggan (MDM)", "Customer", cust_row["id_customer"], "Verified",
                      f"{short(nm, 24)} · NPWP {cust_row['npwp']}"))

    st.markdown('<div class="flow">' + "".join(steps) + "</div>", unsafe_allow_html=True)

    with st.expander("Rincian Work Order, Delivery, Invoice & Pembayaran untuk SO ini"):
        if can_read("Work Order"):
            st.markdown("**Work Order**")
            st.dataframe(wo_rows, use_container_width=True, hide_index=True)
        if can_read("Delivery"):
            st.markdown("**Delivery**")
            st.dataframe(del_rows, use_container_width=True, hide_index=True)
        if can_read("Invoice"):
            st.markdown("**Invoice**")
            st.dataframe(inv_rows, use_container_width=True, hide_index=True)
            st.markdown("**Payment**")
            st.dataframe(pay_rows, use_container_width=True, hide_index=True)

    section("Arsip Dokumen Terkait pada DMS (Document Management System)")
    ref_ids = [selected_so] + del_rows["no_sj"].tolist()
    related_docs = df_dms[df_dms["no_referensi"].isin(ref_ids)]
    if related_docs.empty:
        st.info("Belum ada dokumen DMS yang tertaut ke Sales Order ini.")
    else:
        st.dataframe(related_docs, use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 3: MASTER DATA & DMS
# ==============================================================================
with tab3:
    n_dup = int(df_cust["is_duplicate_npwp"].sum())
    n_nokontak = int(df_cust["is_missing_kontak"].sum())
    n_bb = int(df_inv["jenis_barang"].eq("Bahan_Baku").sum())
    n_pj = int(df_inv["jenis_barang"].eq("Produk_Jadi").sum())

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        kpi_card("Customer Master", fmt_num(len(df_cust)),
                 f"{n_dup} NPWP ganda", "warn" if n_dup else "good", sub=f"{n_nokontak} kontak kosong")
    with m2:
        kpi_card("Product Master", fmt_num(len(df_prod)), f"{df_prod['kategori'].nunique()} kategori",
                 sub="Katalog produk Commercial Printing")
    with m3:
        kpi_card("Material & Stock Master", fmt_num(len(df_inv)), f"{n_bb} bahan baku",
                 sub=f"{n_pj} produk jadi")
    with m4:
        kpi_card("Dokumen Terarsip (DMS)", fmt_num(len(df_dms)), "Terhubung via no_referensi",
                 sub="PO, desain, surat jalan, invoice")

    st.write("")
    section("Repositori Master Data (Single Source of Truth) & Data Referensi")
    mdm_choice = st.radio(
        "Domain Master Data:",
        ["Customer Master (customer)", "Product Master (product)",
         "Material & Stock Master (inventory)", "Reference Data Tables (ref_*)"],
        horizontal=True,
    )

    if mdm_choice == "Customer Master (customer)":
        if not can_read("Customer"):
            st.error(f"Akses Ditolak: Peran {role_info['code']} tidak memiliki otorisasi akses ke tabel customer.")
        else:
            st.caption(f"Otorisasi Akses Peran {role_info['code']}: {role_info['permissions'].get('Customer')}")
            st.dataframe(
                df_cust[["id_customer", "nama_customer_clean", "alamat", "kontak", "npwp", "is_duplicate_npwp"]],
                use_container_width=True, hide_index=True,
                column_config={"alamat": st.column_config.TextColumn("alamat", width="large")},
            )
    elif mdm_choice == "Product Master (product)":
        if not can_read("Product"):
            st.error(f"Akses Ditolak: Peran {role_info['code']} tidak memiliki otorisasi akses ke tabel product.")
        else:
            st.caption(f"Otorisasi Akses Peran {role_info['code']}: {role_info['permissions'].get('Product')}")
            st.dataframe(df_prod, use_container_width=True, hide_index=True,
                         column_config={"spesifikasi": st.column_config.TextColumn("spesifikasi", width="large")})
    elif mdm_choice == "Material & Stock Master (inventory)":
        if not can_read("Inventory"):
            st.error(f"Akses Ditolak: Peran {role_info['code']} tidak memiliki otorisasi akses ke tabel inventory.")
        else:
            st.caption(f"Otorisasi Akses Peran {role_info['code']}: {role_info['permissions'].get('Inventory')}")
            st.dataframe(df_inv, use_container_width=True, hide_index=True)
    else:
        ref_data = pd.DataFrame([
            {"Tabel Referensi": "ref_status_so", "Domain Nilai Standar": "Draft, Approved, In_Production, Delivered, Closed", "Tabel Pengguna": "sales_order"},
            {"Tabel Referensi": "ref_status_qc", "Domain Nilai Standar": "Pending, Pass, Rework", "Tabel Pengguna": "work_order"},
            {"Tabel Referensi": "ref_status_terima", "Domain Nilai Standar": "In_Transit, Received", "Tabel Pengguna": "delivery"},
            {"Tabel Referensi": "ref_status_bayar", "Domain Nilai Standar": "Unpaid, Partial, Paid", "Tabel Pengguna": "invoice"},
            {"Tabel Referensi": "ref_status_verifikasi", "Domain Nilai Standar": "Pending, Verified, Rejected", "Tabel Pengguna": "payment"},
            {"Tabel Referensi": "ref_jenis_barang", "Domain Nilai Standar": "Bahan_Baku, Produk_Jadi", "Tabel Pengguna": "inventory"},
            {"Tabel Referensi": "ref_kategori_produk", "Domain Nilai Standar": "Dokumen bisnis, Produk promosi, Percetakan komersial lainnya", "Tabel Pengguna": "product"},
            {"Tabel Referensi": "ref_satuan", "Domain Nilai Standar": "Lembar, Rim, Buah, Kotak, Meter", "Tabel Pengguna": "inventory"},
            {"Tabel Referensi": "ref_metode_bayar", "Domain Nilai Standar": "Transfer, Giro, Tunai", "Tabel Pengguna": "payment"},
            {"Tabel Referensi": "ref_klasifikasi", "Domain Nilai Standar": "Publik, Internal, Confidential, Registered Confidential, Restricted", "Tabel Pengguna": "dms_document"},
            {"Tabel Referensi": "ref_peran", "Domain Nilai Standar": "MGT, SAL, PPC, GDG, DST, KEU, IT", "Tabel Pengguna": "app_user"},
        ])
        st.dataframe(ref_data, use_container_width=True, hide_index=True,
                     column_config={"Domain Nilai Standar": st.column_config.TextColumn("Domain Nilai Standar", width="large")})

    st.write("")
    section("Registri Dokumen pada DMS")
    klas_col = next((c for c in ["klasifikasi", "klasifikasi_dokumen"] if c in df_dms.columns), None)
    if klas_col:
        d1, d2 = st.columns([1, 2])
        with d1:
            with card():
                section("Dokumen per Klasifikasi")
                kc = df_dms[klas_col].value_counts().reset_index()
                kc.columns = ["Klasifikasi", "Jumlah"]
                fig_k = px.bar(kc.sort_values("Jumlah"), x="Jumlah", y="Klasifikasi", orientation="h", text="Jumlah",
                               color_discrete_sequence=[PALETTE["steel"]])
                fig_k.update_traces(textposition="outside", cliponaxis=False)
                fig_k.update_yaxes(title=None)
                plot(style_fig(fig_k, 300))
        with d2:
            st.dataframe(df_dms, use_container_width=True, hide_index=True, height=360)
    else:
        st.dataframe(df_dms, use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 4: ETL PIPELINE & DATA QUALITY
# ==============================================================================
with tab4:
    avg_dq = df_dq["Skor (%)"].mean()
    n_ok = int((df_dq["Skor (%)"] >= df_dq["Target (%)"]).sum())

    q1, q2, q3 = st.columns(3)
    with q1:
        kpi_card("Rata-rata Skor Kualitas Data", f"{fmt_num(avg_dq, 1)}%", "6 dimensi DAMA-DMBOK",
                 "good" if avg_dq >= 90 else "warn", sub="Completeness hingga Uniqueness")
    with q2:
        kpi_card("Dimensi Memenuhi Target SLA", f"{n_ok} / {len(df_dq)}", "Skor aktual ≥ target",
                 "good" if n_ok == len(df_dq) else "warn", sub="Dibandingkan target SLA per dimensi")
    with q3:
        kpi_card("Job ETL Terdaftar", fmt_num(len(df_etl)), "Batch harian",
                 sub="ETL-01 s.d. ETL-06")

    st.write("")
    with card():
        section("Evaluasi 6 Dimensi Kualitas Data (DAMA-DMBOK)")
        bar_colors = [PALETTE["teal"] if s >= t else PALETTE["amber"]
                      for s, t in zip(df_dq["Skor (%)"], df_dq["Target (%)"])]
        fig_dq = go.Figure()
        fig_dq.add_trace(go.Bar(x=df_dq["Dimensi"], y=df_dq["Skor (%)"], name="Skor Aktual (%)",
                                marker_color=bar_colors, text=df_dq["Skor (%)"], textposition="outside",
                                texttemplate="%{text:.1f}"))
        fig_dq.add_trace(go.Scatter(x=df_dq["Dimensi"], y=df_dq["Target (%)"], name="Target SLA (%)",
                                    mode="lines+markers",
                                    line=dict(color=PALETTE["navy"], width=2, dash="dash")))
        fig_dq.update_yaxes(range=[max(0, df_dq["Skor (%)"].min() - 10), 108], title="Skor (%)")
        plot(style_fig(fig_dq, 320))
        st.caption("Hijau: memenuhi target SLA · Oranye: di bawah target.")

    section("Rincian Temuan & Aturan Validasi")
    st.dataframe(
        df_dq[["Dimensi", "Skor (%)", "Target (%)", "Temuan Utama"]],
        use_container_width=True, hide_index=True,
        column_config={
            "Skor (%)": st.column_config.NumberColumn("Skor (%)", format="%.1f"),
            "Target (%)": st.column_config.NumberColumn("Target (%)", format="%.1f"),
            "Temuan Utama": st.column_config.TextColumn("Temuan Utama", width="large"),
        },
    )

    section("Log Eksekusi Batch Harian (ETL-01 s.d. ETL-06)")
    st.dataframe(df_etl, use_container_width=True, hide_index=True)

    with st.expander("Antrean Perbaikan Data Steward (Anomali Terdeteksi ETL)"):
        st.markdown("**1. Duplikasi NPWP & Kontak Kosong pada `customer` (ETL-01):**")
        anom_cust = df_cust[df_cust["is_duplicate_npwp"] | df_cust["is_missing_kontak"]]
        st.dataframe(anom_cust[["id_customer", "nama_customer", "kontak", "npwp"]],
                     use_container_width=True, hide_index=True)
        st.markdown("**2. Pembayaran Belum Terverifikasi yang Ditahan (ETL-06):**")
        anom_pay = df_pay[df_pay["status_verifikasi"] != "Verified"]
        st.dataframe(anom_pay, use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 5: DATA GOVERNANCE & RBAC
# ==============================================================================
with tab5:
    section("Kebijakan Pengelolaan Data (Data Governance)")
    gov_df = pd.DataFrame([
        {"Kebijakan": "Kepemilikan Data", "Peran Penanggung Jawab": "Data Owner & Data Steward", "Data Clearance": "Confidential / Full Domain Control"},
        {"Kebijakan": "Standardisasi Data", "Peran Penanggung Jawab": "Sales, PPIC, Gudang, IT/DBA", "Data Clearance": "Internal Read/Write (Standard Master Reference Access)"},
        {"Kebijakan": "Kualitas Data", "Peran Penanggung Jawab": "Data Steward & QC Inspector", "Data Clearance": "Internal Validation & Quality Audit Clearance"},
        {"Kebijakan": "Hak Akses Data", "Peran Penanggung Jawab": "Seluruh Unit", "Data Clearance": "Role-Based Clearance (Akses Sesuai Domain Pekerjaan)"},
        {"Kebijakan": "Keamanan Data", "Peran Penanggung Jawab": "IT/DBA & Security Administrator", "Data Clearance": "Restricted / Security Administration Clearance"},
        {"Kebijakan": "Penyimpanan Data", "Peran Penanggung Jawab": "Data Custodian (IT/DBA)", "Data Clearance": "Infrastructure & Storage Maintenance Clearance"},
        {"Kebijakan": "Integrasi Data", "Peran Penanggung Jawab": "IT Integrator & Cross-Functional Units", "Data Clearance": "System Integration & Middleware Exchange Clearance"},
        {"Kebijakan": "Pemeliharaan Data", "Peran Penanggung Jawab": "Data Owner & Auditor Internal / Manajemen", "Data Clearance": "Audit & Change Approval Clearance"},
    ])
    st.dataframe(
        gov_df, use_container_width=True, hide_index=True,
        column_config={
            "Peran Penanggung Jawab": st.column_config.TextColumn(width="large"),
            "Data Clearance": st.column_config.TextColumn(width="large"),
        },
    )

    st.write("")
    section("Matriks Hak Akses Berbasis Peran (Role-Based Access Control)")
    st.caption("C = Create, R = Read, U = Update, D* = Delete terbatas sesuai kebijakan retensi, (-) = tidak ada akses. "
               "Baris yang disorot adalah peran yang sedang aktif.")
    rbac_rows = []
    for r_name, r_val in ROLES.items():
        row = {"Peran": r_name}
        row.update(r_val["permissions"])
        rbac_rows.append(row)
    df_rbac_matrix = pd.DataFrame(rbac_rows)

    def highlight_active(row):
        active = row["Peran"] == selected_role_label
        return ["background-color: #E8EEF6; font-weight: 700" if active else "" for _ in row]

    st.dataframe(df_rbac_matrix.style.apply(highlight_active, axis=1), use_container_width=True, hide_index=True)

    st.write("")
    section("Risk Assessment (Skor = Likelihood × Impact)")
    risk_df = pd.DataFrame([
        {"ID": "R1", "Risiko Teridentifikasi": "Akses tidak sah terhadap data pelanggan", "L": 3, "I": 5, "Pengendalian": "RBAC, MFA, dan review hak akses"},
        {"ID": "R2", "Risiko Teridentifikasi": "Kebocoran file desain atau spesifikasi cetak", "L": 3, "I": 5, "Pengendalian": "Enkripsi, pembatasan akses DMS, kontrol distribusi dokumen"},
        {"ID": "R3", "Risiko Teridentifikasi": "Serangan ransomware terhadap ERP", "L": 3, "I": 5, "Pengendalian": "Segmentasi jaringan, proteksi endpoint, immutable backup"},
        {"ID": "R4", "Risiko Teridentifikasi": "Gangguan ketersediaan database ERP", "L": 3, "I": 5, "Pengendalian": "High Availability (HA), monitoring, failover DR Site"},
        {"ID": "R5", "Risiko Teridentifikasi": "Perubahan Sales Order tanpa otorisasi", "L": 3, "I": 4, "Pengendalian": "Otorisasi berjenjang dan audit trail"},
        {"ID": "R6", "Risiko Teridentifikasi": "Manipulasi data Inventory", "L": 3, "I": 4, "Pengendalian": "Validasi stok, persetujuan mutasi, pencatatan aktivitas"},
        {"ID": "R7", "Risiko Teridentifikasi": "Kegagalan pemulihan dari backup", "L": 2, "I": 5, "Pengendalian": "Verifikasi backup dan pengujian restore berkala"},
    ])
    risk_df["Skor (LxI)"] = risk_df["L"] * risk_df["I"]
    risk_df["Tingkat"] = risk_df["Skor (LxI)"].apply(lambda s: "Tinggi" if s >= 12 else ("Sedang" if s >= 6 else "Rendah"))

    r_left, r_right = st.columns([2, 3])
    with r_left:
        with card():
            section("Peta Risiko (Likelihood × Impact)")
            z = [[l * i for i in range(1, 6)] for l in range(1, 6)]
            fig_hm = go.Figure(go.Heatmap(
                z=z, x=[1, 2, 3, 4, 5], y=[1, 2, 3, 4, 5], zmin=1, zmax=25, showscale=False, hoverinfo="skip",
                colorscale=[[0, "#DDEBE7"], [0.1875, "#DDEBE7"], [0.1875, "#F7E8C6"], [0.4375, "#F7E8C6"],
                            [0.4375, "#F0C2BC"], [1, "#F0C2BC"]],
                text=z, texttemplate="%{text}", textfont=dict(color="#94A3B8", size=11),
            ))
            grp = risk_df.groupby(["L", "I"])["ID"].apply(list).reset_index()
            grp["txt"] = grp["ID"].apply(lambda ids: "<br>".join(", ".join(ids[i:i + 2]) for i in range(0, len(ids), 2)))
            fig_hm.add_trace(go.Scatter(
                x=grp["I"], y=grp["L"], mode="text", text=grp["txt"], showlegend=False,
                textfont=dict(color=PALETTE["navy"], size=13, family=PLOT_FONT),
                hovertext=grp["ID"].apply(", ".join), hoverinfo="text",
            ))
            fig_hm.update_xaxes(title="Impact (I)", tickmode="linear", dtick=1, showgrid=False)
            fig_hm.update_yaxes(title="Likelihood (L)", tickmode="linear", dtick=1, showgrid=False)
            plot(style_fig(fig_hm, 340))
            st.caption("Hijau: rendah · Kuning: sedang · Merah: tinggi (skor ≥ 12).")
    with r_right:
        st.dataframe(
            risk_df[["ID", "Risiko Teridentifikasi", "L", "I", "Skor (LxI)", "Tingkat"]],
            use_container_width=True, hide_index=True, height=340,
            column_config={
                "Risiko Teridentifikasi": st.column_config.TextColumn(width="large"),
                "Skor (LxI)": st.column_config.ProgressColumn("Skor (LxI)", min_value=0, max_value=25, format="%d"),
            },
        )

    st.write("")
    section("Mitigasi Risiko")
    st.dataframe(
        risk_df[["ID", "Risiko Teridentifikasi", "Tingkat", "Pengendalian"]],
        use_container_width=True, hide_index=True,
        column_config={
            "Risiko Teridentifikasi": st.column_config.TextColumn(width="large"),
            "Pengendalian": st.column_config.TextColumn("Rekomendasi Pengendalian", width="large"),
        },
    )

st.caption("Sumber rancangan: Laporan Tugas Besar Management Data Enterprise — Analisis dan Perancangan Arsitektur Data "
           "PT Jasuindo Tiga Perkasa Tbk · Framework DAMA-DMBOK.")
