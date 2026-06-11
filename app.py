from pathlib import Path
import zipfile

import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Dashboard Sebaran Isu Parameter Kualitas Air",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# THEME
# --------------------------------------------------
SOFT_COLORS = [
    "#6C8EAD", "#D98C8C", "#93B69C", "#D7AE5F",
    "#9C8BC3", "#6FB1B4", "#E2A9C3", "#B6A58E",
]
PARAM_COLOR_MAP = {
    "Iron": "#C97C5D",
    "Salinity": "#6C8EAD",
    "Fluoride": "#8FB996",
    "Arsenic": "#A67FB5",
    "Nitrate": "#D7AE5F",
}

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #f7fbff 0%, #fbfcff 45%, #fffdf8 100%);
    }
    .block-container {
        padding-top: 1.15rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }
    .hero-card {
        background: linear-gradient(135deg, #54779a 0%, #8db3c9 52%, #ead7df 100%);
        border-radius: 24px;
        padding: 28px 30px;
        color: white;
        box-shadow: 0 14px 32px rgba(84, 119, 154, 0.18);
        margin-bottom: 14px;
    }
    .hero-card h1 {
        margin: 0;
        font-size: 31px;
        font-weight: 800;
        letter-spacing: -0.4px;
    }
    .hero-card p {
        margin: 8px 0 0 0;
        font-size: 14.8px;
        line-height: 1.6;
        opacity: 0.98;
    }
    .note-box {
        background: rgba(255,255,255,0.68);
        border: 1px solid #e7edf3;
        border-radius: 16px;
        padding: 13px 15px;
        margin: 8px 0 14px 0;
        color: #4b6075;
        font-size: 13px;
    }
    .metric-card {
        background: rgba(255,255,255,0.94);
        border: 1px solid #edf1f5;
        border-radius: 18px;
        padding: 14px 15px;
        min-height: 118px;
        box-shadow: 0 8px 18px rgba(77, 111, 144, 0.08);
    }
    .metric-label {
        color: #67778b;
        font-size: 11.8px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.3px;
        margin-bottom: 8px;
    }
    .metric-value {
        color: #203244;
        font-size: 19px;
        line-height: 1.18;
        font-weight: 800;
        overflow-wrap: anywhere;
    }
    .metric-caption {
        color: #7b8a9c;
        font-size: 11.4px;
        margin-top: 8px;
        line-height: 1.45;
    }
    .section-title {
        font-size: 21px;
        font-weight: 800;
        color: #35506c;
        margin-top: 6px;
        margin-bottom: 8px;
    }
    .chart-note {
        background: #ffffffd9;
        border-left: 4px solid #9bb5cc;
        padding: 9px 11px;
        border-radius: 0 12px 12px 0;
        color: #607487;
        font-size: 12.8px;
        margin-top: -2px;
        margin-bottom: 10px;
    }
    .summary-box {
        background: #fffdf7;
        border: 1px solid #f2e7c8;
        color: #6b6249;
        border-radius: 16px;
        padding: 14px 15px;
        margin: 8px 0 16px 0;
        font-size: 13.3px;
        line-height: 1.6;
    }
    .pill-box {
        background: #f8fbff;
        border: 1px solid #e5edf6;
        border-radius: 15px;
        padding: 13px 15px;
        height: 100%;
    }
    .pill-title {
        font-size: 14.5px;
        font-weight: 700;
        color: #38516a;
        margin-bottom: 5px;
    }
    .small-text {
        font-size: 12.4px;
        color: #64748b;
        line-height: 1.55;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent / "data"


@st.cache_data(show_spinner=False)
def load_full_data() -> pd.DataFrame:
    zip_path = DATA_DIR / "water_quality_cleaned_csv.zip"
    if zip_path.exists():
        with zipfile.ZipFile(zip_path) as zf:
            csv_name = zf.namelist()[0]
            with zf.open(csv_name) as f:
                df = pd.read_csv(f)
    else:
        xlsx_path = DATA_DIR / "water_quality_cleaned_sample_summary.xlsx"
        df = pd.read_excel(xlsx_path, sheet_name="sample_cleaned_data")

    df.columns = [str(c).strip().lower() for c in df.columns]
    text_cols = [
        "state_name", "district_name", "block_name", "panchayat_name",
        "village_name", "habitation_name", "quality_parameter"
    ]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    if "year" in df.columns:
        df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    return df


def format_number(x, decimals=0):
    if pd.isna(x):
        return "-"
    try:
        if decimals == 0:
            return f"{int(round(float(x))):,}".replace(",", ".")
        return f"{float(x):,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return str(x)


def metric_card(label: str, value: str, caption: str = ""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chart_note(text: str):
    st.markdown(f'<div class="chart-note">{text}</div>', unsafe_allow_html=True)


def info_box(title: str, text: str):
    st.markdown(
        f"""
        <div class="pill-box">
            <div class="pill-title">{title}</div>
            <div class="small-text">{text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def top_value_and_count(series: pd.Series):
    vc = series.value_counts()
    if vc.empty:
        return "-", 0
    return vc.index[0], int(vc.iloc[0])


def recommendation_for_parameter(param: str) -> str:
    recommendations = {
        "Iron": "Perhatikan perubahan warna, rasa, atau endapan pada air. Pemeriksaan lanjutan dapat membantu memastikan kondisi air yang digunakan sehari-hari.",
        "Salinity": "Perlu perhatian pada rasa asin pada air dan kemungkinan pengaruh kondisi geologi atau air laut. Sumber air alternatif dapat dipertimbangkan bila diperlukan.",
        "Fluoride": "Pemeriksaan lanjutan penting karena fluoride tertentu dapat berkaitan dengan kesehatan gigi dan tulang bila berada pada kadar yang tidak aman.",
        "Arsenic": "Perlu kewaspadaan lebih tinggi dan dorongan untuk pemeriksaan laboratorium, karena arsenic termasuk parameter yang perlu diawasi dari sisi kesehatan lingkungan.",
        "Nitrate": "Perhatikan kemungkinan pengaruh aktivitas pertanian, pupuk, atau limbah domestik. Perlindungan sumber air dan edukasi penggunaan air bersih menjadi penting.",
    }
    return recommendations.get(param, "Lakukan pemantauan lanjutan dan edukasi masyarakat sesuai kondisi wilayah.")




ATTENTION_PARAMETERS = {"Arsenic", "Fluoride", "Nitrate"}


def build_scope_insight(df_view: pd.DataFrame) -> str:
    """Create a short narrative based on the currently filtered region."""
    total = len(df_view)
    dominant_param, dominant_param_count = top_value_and_count(df_view["quality_parameter"])
    dominant_param_share = (dominant_param_count / total * 100) if total else 0

    n_state = df_view["state_name"].nunique()
    n_district = df_view["district_name"].nunique()

    if n_state == 1 and n_district == 1:
        focus_label = "village dengan catatan terbanyak"
        focus_region, focus_count = top_value_and_count(df_view["village_name"])
    elif n_state == 1:
        focus_label = "district dengan catatan terbanyak"
        focus_region, focus_count = top_value_and_count(df_view["district_name"])
    else:
        focus_label = "state dengan catatan terbanyak"
        focus_region, focus_count = top_value_and_count(df_view["state_name"])

    peak_year, peak_year_count = top_value_and_count(df_view["year"].astype(str))
    diversity = df_view["quality_parameter"].nunique()

    return (
        f"Pada cakupan data yang sedang dipilih, terdapat <b>{format_number(total)}</b> catatan lokasi kualitas air. "
        f"Parameter yang paling sering tercatat adalah <b>{dominant_param}</b> "
        f"({format_number(dominant_param_share, 2)}% dari catatan terfilter). "
        f"{focus_label.capitalize()} adalah <b>{focus_region}</b> dengan <b>{format_number(focus_count)}</b> catatan. "
        f"Tahun dengan catatan terbanyak adalah <b>{peak_year}</b>. "
        f"Terdapat <b>{format_number(diversity)}</b> jenis parameter yang muncul, sehingga rekomendasi perlu mempertimbangkan parameter dominan dan variasi parameter di wilayah tersebut."
    )


def region_display_name(row: pd.Series, level: str) -> str:
    if level == "State":
        return str(row.get("state_name", "-"))
    if level == "District":
        return f"{row.get('district_name', '-')} - {row.get('state_name', '-')}"
    if level == "Block":
        return f"{row.get('block_name', '-')} - {row.get('district_name', '-')}"
    if level == "Village":
        return f"{row.get('village_name', '-')} - {row.get('district_name', '-')}"
    return f"{row.get('habitation_name', '-')} - {row.get('district_name', '-')}"


def auto_region_level(df_view: pd.DataFrame) -> str:
    """Choose a useful region level based on the currently filtered data."""
    n_state = df_view["state_name"].nunique()
    n_district = df_view["district_name"].nunique()
    if n_state == 1 and n_district == 1:
        return "Village"
    if n_state == 1:
        return "District"
    return "State"


def build_region_recommendations(df_view: pd.DataFrame, level: str, top_n: int) -> pd.DataFrame:
    level_cols = {
        "State": ["state_name"],
        "District": ["state_name", "district_name"],
        "Block": ["state_name", "district_name", "block_name"],
        "Village": ["state_name", "district_name", "village_name"],
        "Habitation": ["state_name", "district_name", "habitation_name"],
    }
    group_cols = level_cols[level]
    rows = []

    for keys, g in df_view.groupby(group_cols, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        base = {col: val for col, val in zip(group_cols, keys)}
        vc = g["quality_parameter"].value_counts()
        dominant_param = vc.index[0] if not vc.empty else "-"
        dominant_count = int(vc.iloc[0]) if not vc.empty else 0
        total = int(len(g))
        share_dominant = (dominant_count / total * 100) if total else 0
        params = sorted(g["quality_parameter"].dropna().unique().tolist())
        attention = [p for p in params if p in ATTENTION_PARAMETERS]
        peak_year = str(g["year"].value_counts().idxmax()) if not g.empty else "-"
        row = {
            **base,
            "wilayah": region_display_name(pd.Series(base), level),
            "tingkat_wilayah": level,
            "jumlah_catatan": total,
            "jumlah_parameter": len(params),
            "parameter_dominan": dominant_param,
            "catatan_parameter_dominan": dominant_count,
            "persentase_parameter_dominan": share_dominant,
            "parameter_perhatian": ", ".join(attention) if attention else "-",
            "tahun_catatan_terbanyak": peak_year,
            "daftar_parameter": ", ".join(params),
        }
        rows.append(row)

    out = pd.DataFrame(rows)
    if out.empty:
        return out

    q50 = out["jumlah_catatan"].quantile(0.50)
    q75 = out["jumlah_catatan"].quantile(0.75)

    def score_row(r):
        score = 0
        if r["jumlah_catatan"] >= q75:
            score += 2
        elif r["jumlah_catatan"] >= q50:
            score += 1
        if r["parameter_perhatian"] != "-":
            score += 1
        if "Arsenic" in str(r["parameter_perhatian"]):
            score += 1
        if r["jumlah_parameter"] >= 3:
            score += 1
        return score

    out["priority_score"] = out.apply(score_row, axis=1)

    def priority_label(score):
        if score >= 4:
            return "Prioritas edukasi & pemeriksaan lanjutan"
        if score >= 2:
            return "Pemantauan berkala"
        return "Pemantauan dasar"

    out["kategori_rekomendasi"] = out["priority_score"].apply(priority_label)

    def recommendation_text(r):
        next_level = {
            "State": "district",
            "District": "village/habitation",
            "Block": "village/habitation",
            "Village": "habitation",
            "Habitation": "sumber air/rumah tangga terdekat",
        }.get(level, "wilayah rinci")

        base = (
            f"Fokuskan komunikasi publik pada parameter {r['parameter_dominan']} karena menjadi catatan paling dominan "
            f"di wilayah ini ({format_number(r['persentase_parameter_dominan'], 2)}%). "
        )
        if r["parameter_perhatian"] != "-":
            base += (
                f"Parameter perhatian yang juga muncul: {r['parameter_perhatian']}. "
                "Disarankan ada edukasi masyarakat dan pemeriksaan lanjutan bila data akan digunakan untuk keputusan teknis. "
            )
        if r["jumlah_parameter"] >= 3:
            base += "Karena variasi parameter cukup beragam, pemantauan sebaiknya tidak hanya berfokus pada satu parameter. "
        if r["kategori_rekomendasi"] == "Prioritas edukasi & pemeriksaan lanjutan":
            base += f"Prioritaskan penelusuran pada level {next_level} dengan catatan tertinggi dan siapkan materi edukasi yang spesifik wilayah."
        elif r["kategori_rekomendasi"] == "Pemantauan berkala":
            base += f"Lakukan pemantauan berkala dan tinjau {next_level} yang paling sering muncul dalam data."
        else:
            base += "Cukup dilakukan pemantauan dasar dan pembaruan data secara rutin."
        return base

    out["rekomendasi_berbasis_wilayah"] = out.apply(recommendation_text, axis=1)
    return out.sort_values(["priority_score", "jumlah_catatan"], ascending=[False, False]).head(top_n)


def get_filtered_data(df: pd.DataFrame):
    st.sidebar.header("🔎 Filter Dashboard")

    year_options = sorted([int(x) for x in df["year"].dropna().unique().tolist()]) if "year" in df.columns else []
    selected_years = st.sidebar.multiselect("Tahun", year_options, default=year_options)

    state_options = sorted(df["state_name"].dropna().unique().tolist())
    selected_states = st.sidebar.multiselect("State / Provinsi", state_options)

    base = df.copy()
    if selected_years:
        base = base[base["year"].isin(selected_years)]
    if selected_states:
        base = base[base["state_name"].isin(selected_states)]

    district_options = sorted(base["district_name"].dropna().unique().tolist())
    selected_districts = st.sidebar.multiselect("District / Kabupaten", district_options)

    parameter_options = sorted(base["quality_parameter"].dropna().unique().tolist())
    selected_parameters = st.sidebar.multiselect("Parameter Kualitas Air", parameter_options)

    keyword = st.sidebar.text_input("Cari lokasi (village / habitation)")
    top_n = st.sidebar.slider("Jumlah baris Top ranking", min_value=5, max_value=20, value=10)

    filtered = base.copy()
    if selected_districts:
        filtered = filtered[filtered["district_name"].isin(selected_districts)]
    if selected_parameters:
        filtered = filtered[filtered["quality_parameter"].isin(selected_parameters)]
    if keyword.strip():
        k = keyword.strip().lower()
        filtered = filtered[
            filtered["village_name"].str.lower().str.contains(k, na=False)
            | filtered["habitation_name"].str.lower().str.contains(k, na=False)
            | filtered["panchayat_name"].str.lower().str.contains(k, na=False)
            | filtered["block_name"].str.lower().str.contains(k, na=False)
        ]

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "Jumlah catatan lokasi yang tinggi menunjukkan banyaknya lokasi yang tercatat dalam dataset, bukan otomatis menunjukkan tingkat pencemaran paling parah."
    )

    return filtered, top_n


# --------------------------------------------------
# PAGE RENDERERS
# --------------------------------------------------
def render_overview(df_view: pd.DataFrame, top_n: int):
    st.markdown('<div class="section-title">Ringkasan Umum</div>', unsafe_allow_html=True)

    total_locations = len(df_view)
    n_states = df_view["state_name"].nunique()
    n_districts = df_view["district_name"].nunique()
    n_habitations = df_view["habitation_name"].nunique()
    dominant_param, dominant_param_count = top_value_and_count(df_view["quality_parameter"])
    dominant_state, dominant_state_count = top_value_and_count(df_view["state_name"])

    cols = st.columns(6)
    with cols[0]:
        metric_card("Total Catatan Lokasi", format_number(total_locations), "jumlah lokasi kualitas air yang tercatat")
    with cols[1]:
        metric_card("Jumlah State", format_number(n_states), "wilayah tingkat state pada data")
    with cols[2]:
        metric_card("Jumlah District", format_number(n_districts), "wilayah tingkat district pada data")
    with cols[3]:
        metric_card("Habitation Unik", format_number(n_habitations), "permukiman unik yang tercatat")
    with cols[4]:
        metric_card("Parameter Dominan", dominant_param, f"muncul pada {format_number(dominant_param_count)} catatan")
    with cols[5]:
        metric_card("State Dominan", dominant_state, f"memiliki {format_number(dominant_state_count)} catatan")

    st.markdown(
        f"""
        <div class="summary-box">
        <b>Insight singkat:</b> Pada data yang sedang ditampilkan, parameter yang paling sering tercatat adalah <b>{dominant_param}</b>.
        State dengan jumlah catatan lokasi terbanyak adalah <b>{dominant_state}</b>. Ringkasan ini membantu pembaca melihat isu kualitas air yang paling sering muncul dan wilayah yang paling sering tercatat dalam dataset.
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1.02, 1])
    with c1:
        param_dist = df_view["quality_parameter"].value_counts().reset_index()
        param_dist.columns = ["quality_parameter", "jumlah_catatan"]
        fig = px.pie(
            param_dist,
            names="quality_parameter",
            values="jumlah_catatan",
            hole=0.55,
            color="quality_parameter",
            color_discrete_map=PARAM_COLOR_MAP,
            title="Komposisi Parameter Kualitas Air",
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(height=405, legend_title_text="Parameter")
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Menunjukkan proporsi setiap parameter pada data yang sedang dipilih.")

    with c2:
        top_states = (
            df_view.groupby("state_name", as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
            .sort_values("jumlah_catatan", ascending=False)
            .head(top_n)
        )
        fig = px.bar(
            top_states,
            x="jumlah_catatan",
            y="state_name",
            orientation="h",
            color="state_name",
            color_discrete_sequence=SOFT_COLORS,
            title=f"Top {top_n} State dengan Catatan Terbanyak",
            labels={"jumlah_catatan": "Jumlah Catatan Lokasi", "state_name": "State"},
        )
        fig.update_layout(height=405, showlegend=False, yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Membandingkan state berdasarkan banyaknya lokasi yang tercatat dalam dataset.")

    c3, c4 = st.columns([1, 1])
    with c3:
        year_counts = (
            df_view.groupby("year", as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
            .dropna(subset=["year"])
            .sort_values("year")
        )
        fig = px.line(
            year_counts,
            x="year",
            y="jumlah_catatan",
            markers=True,
            title="Tren Jumlah Catatan Lokasi per Tahun",
            labels={"year": "Tahun", "jumlah_catatan": "Jumlah Catatan Lokasi"},
        )
        fig.update_traces(line_color="#6C8EAD", marker_color="#D98C8C", line_width=4)
        fig.update_layout(height=390)
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Memperlihatkan perubahan jumlah catatan lokasi dari tahun ke tahun.")

    with c4:
        top_districts = (
            df_view.groupby(["state_name", "district_name"], as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
            .sort_values("jumlah_catatan", ascending=False)
            .head(top_n)
        )
        top_districts["wilayah"] = top_districts["district_name"] + " - " + top_districts["state_name"]
        fig = px.bar(
            top_districts,
            x="jumlah_catatan",
            y="wilayah",
            orientation="h",
            color="state_name",
            color_discrete_sequence=SOFT_COLORS,
            title=f"Top {top_n} District dengan Catatan Terbanyak",
            labels={"jumlah_catatan": "Jumlah Catatan Lokasi", "wilayah": "District - State"},
        )
        fig.update_layout(height=390, yaxis=dict(categoryorder="total ascending"), legend_title_text="State")
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Menunjukkan district yang paling sering muncul dalam catatan kualitas air.")


def render_trends(df_view: pd.DataFrame):
    st.markdown('<div class="section-title">Tren Tahunan</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([1.03, 1])
    with c1:
        trend_param = (
            df_view.groupby(["year", "quality_parameter"], as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
            .dropna(subset=["year"])
            .sort_values(["year", "quality_parameter"])
        )
        fig = px.line(
            trend_param,
            x="year",
            y="jumlah_catatan",
            color="quality_parameter",
            markers=True,
            color_discrete_map=PARAM_COLOR_MAP,
            title="Tren Jumlah Catatan per Parameter",
            labels={"year": "Tahun", "jumlah_catatan": "Jumlah Catatan Lokasi", "quality_parameter": "Parameter"},
        )
        fig.update_layout(height=430)
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Setiap garis menunjukkan perubahan jumlah catatan untuk satu parameter dari tahun ke tahun.")

    with c2:
        share_param = trend_param.copy()
        total_by_year = share_param.groupby("year")["jumlah_catatan"].transform("sum")
        share_param["persentase"] = share_param["jumlah_catatan"] / total_by_year * 100
        fig = px.bar(
            share_param,
            x="year",
            y="persentase",
            color="quality_parameter",
            color_discrete_map=PARAM_COLOR_MAP,
            barmode="stack",
            title="Komposisi Parameter per Tahun",
            labels={"year": "Tahun", "persentase": "Persentase", "quality_parameter": "Parameter"},
        )
        fig.update_layout(height=430, yaxis_ticksuffix="%")
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Memudahkan pembaca melihat parameter mana yang paling dominan pada setiap tahun.")

    year_summary = (
        df_view.groupby("year", as_index=False)
        .agg(
            jumlah_catatan=("record_count", "count"),
            jumlah_state=("state_name", "nunique"),
            jumlah_district=("district_name", "nunique"),
            jumlah_habitation=("habitation_name", "nunique"),
        )
        .dropna(subset=["year"])
        .sort_values("year")
    )
    st.subheader("Ringkasan Tahunan")
    st.dataframe(year_summary, use_container_width=True, hide_index=True)
    chart_note("Tabel merangkum cakupan data tiap tahun secara ringkas.")


def render_regional(df_view: pd.DataFrame, top_n: int):
    st.markdown('<div class="section-title">Analisis Wilayah</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([1.03, 1])
    with c1:
        heat_df = (
            df_view.groupby(["state_name", "quality_parameter"], as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
        )
        top_states = (
            heat_df.groupby("state_name", as_index=False)["jumlah_catatan"].sum()
            .sort_values("jumlah_catatan", ascending=False)
            .head(min(top_n, 12))["state_name"]
            .tolist()
        )
        heat_df = heat_df[heat_df["state_name"].isin(top_states)]
        heat_pivot = heat_df.pivot(index="state_name", columns="quality_parameter", values="jumlah_catatan").fillna(0)
        fig = px.imshow(
            heat_pivot,
            aspect="auto",
            color_continuous_scale=[[0, "#f7fbff"], [0.35, "#c6d9ea"], [0.7, "#94b7c9"], [1, "#4d6f90"]],
            title="Heatmap State × Parameter",
            labels=dict(x="Parameter", y="State", color="Jumlah Catatan"),
        )
        fig.update_layout(height=455)
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Semakin gelap warnanya, semakin banyak catatan pada kombinasi state dan parameter tersebut.")

    with c2:
        stacked = (
            df_view.groupby(["state_name", "quality_parameter"], as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
        )
        top_states2 = (
            stacked.groupby("state_name", as_index=False)["jumlah_catatan"].sum()
            .sort_values("jumlah_catatan", ascending=False)
            .head(min(top_n, 10))["state_name"]
            .tolist()
        )
        stacked = stacked[stacked["state_name"].isin(top_states2)]
        fig = px.bar(
            stacked,
            x="state_name",
            y="jumlah_catatan",
            color="quality_parameter",
            color_discrete_map=PARAM_COLOR_MAP,
            barmode="stack",
            title="Komposisi Parameter pada State Utama",
            labels={"state_name": "State", "jumlah_catatan": "Jumlah Catatan Lokasi", "quality_parameter": "Parameter"},
        )
        fig.update_layout(height=455, xaxis_tickangle=-35)
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Menunjukkan parameter apa yang paling menonjol pada state dengan catatan lokasi tertinggi.")

    c3, c4 = st.columns(2)
    with c3:
        top_village = (
            df_view.groupby(["state_name", "district_name", "village_name"], as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
            .sort_values("jumlah_catatan", ascending=False)
            .head(top_n)
        )
        top_village["wilayah"] = top_village["village_name"] + " - " + top_village["district_name"]
        fig = px.bar(
            top_village,
            x="jumlah_catatan",
            y="wilayah",
            orientation="h",
            color="state_name",
            color_discrete_sequence=SOFT_COLORS,
            title=f"Top {top_n} Village dengan Catatan Tertinggi",
            labels={"jumlah_catatan": "Jumlah Catatan Lokasi", "wilayah": "Village - District"},
        )
        fig.update_layout(height=400, yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Menyoroti desa/village yang paling sering muncul dalam data.")

    with c4:
        top_hab = (
            df_view.groupby(["state_name", "district_name", "habitation_name"], as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
            .sort_values("jumlah_catatan", ascending=False)
            .head(top_n)
        )
        top_hab["wilayah"] = top_hab["habitation_name"] + " - " + top_hab["district_name"]
        fig = px.bar(
            top_hab,
            x="jumlah_catatan",
            y="wilayah",
            orientation="h",
            color="state_name",
            color_discrete_sequence=SOFT_COLORS,
            title=f"Top {top_n} Habitation dengan Catatan Tertinggi",
            labels={"jumlah_catatan": "Jumlah Catatan Lokasi", "wilayah": "Habitation - District"},
        )
        fig.update_layout(height=400, yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(fig, use_container_width=True)
        chart_note("Menampilkan permukiman/habitation yang paling banyak tercatat dalam dataset.")


def render_parameter_focus(df_view: pd.DataFrame, top_n: int):
    st.markdown('<div class="section-title">Parameter Deep Dive</div>', unsafe_allow_html=True)

    parameter_list = sorted(df_view["quality_parameter"].dropna().unique().tolist())
    if not parameter_list:
        st.info("Tidak ada parameter yang tersedia pada filter saat ini.")
        return

    selected_param = st.selectbox("Pilih parameter untuk dianalisis lebih lanjut", parameter_list)
    df_param = df_view[df_view["quality_parameter"] == selected_param].copy()

    total_param = len(df_param)
    state_param, state_param_count = top_value_and_count(df_param["state_name"])
    district_param, district_param_count = top_value_and_count(df_param["district_name"])
    year_param, year_param_count = top_value_and_count(df_param["year"].astype(str))

    cols = st.columns(4)
    with cols[0]:
        metric_card("Total Catatan Parameter", format_number(total_param), f"jumlah catatan untuk {selected_param}")
    with cols[1]:
        metric_card("State Tertinggi", state_param, f"{format_number(state_param_count)} catatan")
    with cols[2]:
        metric_card("District Tertinggi", district_param, f"{format_number(district_param_count)} catatan")
    with cols[3]:
        metric_card("Tahun Tertinggi", year_param, f"{format_number(year_param_count)} catatan")

    st.markdown(
        f"""
        <div class="summary-box">
        <b>Insight {selected_param}:</b> Parameter ini tercatat sebanyak <b>{format_number(total_param)}</b> kali pada data yang sedang dipilih.
        State dengan catatan tertinggi adalah <b>{state_param}</b>. Informasi ini membantu melihat wilayah mana yang paling sering terkait dengan parameter <b>{selected_param}</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1.03, 1])
    with c1:
        trend_param = (
            df_param.groupby("year", as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
            .dropna(subset=["year"])
            .sort_values("year")
        )
        fig = px.line(
            trend_param,
            x="year",
            y="jumlah_catatan",
            markers=True,
            title=f"Tren {selected_param} per Tahun",
            labels={"year": "Tahun", "jumlah_catatan": "Jumlah Catatan Lokasi"},
        )
        fig.update_traces(line_color=PARAM_COLOR_MAP.get(selected_param, "#6C8EAD"), line_width=4)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        chart_note(f"Memperlihatkan perkembangan jumlah catatan untuk parameter {selected_param} dari tahun ke tahun.")

    with c2:
        top_state_param = (
            df_param.groupby("state_name", as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
            .sort_values("jumlah_catatan", ascending=False)
            .head(top_n)
        )
        fig = px.bar(
            top_state_param,
            x="jumlah_catatan",
            y="state_name",
            orientation="h",
            color="state_name",
            color_discrete_sequence=SOFT_COLORS,
            title=f"Top {top_n} State untuk {selected_param}",
            labels={"jumlah_catatan": "Jumlah Catatan Lokasi", "state_name": "State"},
        )
        fig.update_layout(height=400, showlegend=False, yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(fig, use_container_width=True)
        chart_note(f"Membandingkan state dengan jumlah catatan {selected_param} tertinggi.")

    c3, c4 = st.columns(2)
    with c3:
        top_dist_param = (
            df_param.groupby(["state_name", "district_name"], as_index=False)
            .size()
            .rename(columns={"size": "jumlah_catatan"})
            .sort_values("jumlah_catatan", ascending=False)
            .head(top_n)
        )
        top_dist_param["wilayah"] = top_dist_param["district_name"] + " - " + top_dist_param["state_name"]
        fig = px.bar(
            top_dist_param,
            x="jumlah_catatan",
            y="wilayah",
            orientation="h",
            color="state_name",
            color_discrete_sequence=SOFT_COLORS,
            title=f"Top {top_n} District untuk {selected_param}",
            labels={"jumlah_catatan": "Jumlah Catatan Lokasi", "wilayah": "District - State"},
        )
        fig.update_layout(height=400, yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(fig, use_container_width=True)
        chart_note(f"Menunjukkan district yang paling sering tercatat untuk parameter {selected_param}.")

    with c4:
        rec_text = recommendation_for_parameter(selected_param)
        info_box(
            f"Rekomendasi edukatif untuk {selected_param}",
            rec_text,
        )
        param_share = round((total_param / len(df_view)) * 100, 2) if len(df_view) else 0
        info_box(
            "Makna hasil",
            f"Pada filter saat ini, parameter <b>{selected_param}</b> menyumbang sekitar <b>{format_number(param_share, 2)}%</b> dari seluruh catatan lokasi yang tampil. Angka ini membantu membaca tingkat dominasi parameter pada data yang sedang dianalisis.",
        )


def render_detail(df_view: pd.DataFrame, top_n: int):
    st.markdown('<div class="section-title">Detail Lokasi & Rekomendasi</div>', unsafe_allow_html=True)

    dominant_param, _ = top_value_and_count(df_view["quality_parameter"])
    dominant_state, _ = top_value_and_count(df_view["state_name"])

    st.markdown(
        f"""
        <div class="summary-box">
        <b>Insight wilayah terfilter:</b> {build_scope_insight(df_view)}
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        info_box(
            "Cara membaca hasil",
            "Rekomendasi di bawah ini mengikuti cakupan data yang sedang difilter. Jika filter dikosongkan, rekomendasi berlaku untuk seluruh wilayah pada dataset. Jika memilih state/district tertentu, rekomendasi otomatis mengikuti wilayah tersebut.",
        )
    with c2:
        info_box(
            "Ringkasan cepat",
            f"Parameter dominan saat ini adalah <b>{dominant_param}</b> dan state dengan catatan terbanyak adalah <b>{dominant_state}</b>. Informasi ini dipakai sebagai dasar awal rekomendasi wilayah, bukan sebagai penilaian tingkat pencemaran.",
        )

    st.subheader("Rekomendasi Berbasis Wilayah")
    auto_level = auto_region_level(df_view)
    level_options = ["Otomatis", "State", "District", "Block", "Village", "Habitation"]
    selected_level = st.selectbox(
        "Tingkat wilayah rekomendasi",
        level_options,
        index=0,
        help="Pilih 'Otomatis' agar dashboard menyesuaikan tingkat wilayah berdasarkan filter. Contoh: seluruh data → State, satu State → District, satu District → Village.",
    )
    level = auto_level if selected_level == "Otomatis" else selected_level

    region_rec = build_region_recommendations(df_view, level, top_n)
    if region_rec.empty:
        st.info("Belum ada data yang cukup untuk membentuk rekomendasi berbasis wilayah.")
    else:
        st.caption(f"Rekomendasi berikut dihitung pada tingkat **{level}** berdasarkan data yang sedang terfilter.")
        c3, c4 = st.columns([1.05, 1])
        with c3:
            fig = px.scatter(
                region_rec,
                x="jumlah_catatan",
                y="jumlah_parameter",
                size="jumlah_catatan",
                color="kategori_rekomendasi",
                hover_name="wilayah",
                hover_data={
                    "parameter_dominan": True,
                    "parameter_perhatian": True,
                    "tahun_catatan_terbanyak": True,
                    "jumlah_catatan": True,
                    "jumlah_parameter": True,
                },
                title=f"Matriks Prioritas Wilayah ({level})",
                labels={
                    "jumlah_catatan": "Jumlah Catatan Lokasi",
                    "jumlah_parameter": "Jumlah Jenis Parameter",
                    "kategori_rekomendasi": "Kategori Rekomendasi",
                },
                color_discrete_sequence=["#D98C8C", "#D7AE5F", "#93B69C", "#6C8EAD"],
            )
            fig.update_layout(height=420)
            st.plotly_chart(fig, use_container_width=True)
            chart_note("Matriks ini membantu memprioritaskan wilayah berdasarkan banyaknya catatan lokasi dan keragaman parameter yang muncul.")

        with c4:
            top_row = region_rec.iloc[0]
            info_box(
                "Wilayah prioritas teratas",
                f"<b>{top_row['wilayah']}</b> masuk kategori <b>{top_row['kategori_rekomendasi']}</b>. Parameter dominannya adalah <b>{top_row['parameter_dominan']}</b>, dengan {format_number(top_row['jumlah_catatan'])} catatan lokasi dan {format_number(top_row['jumlah_parameter'])} jenis parameter.",
            )
            info_box(
                "Aksi yang dapat dipertimbangkan",
                "Gunakan daftar rekomendasi wilayah sebagai bahan komunikasi publik, edukasi masyarakat, dan penentuan area yang perlu ditinjau lebih lanjut. Tetap perlukan data kadar pencemar dan pemeriksaan lapangan untuk keputusan teknis.",
            )

        display_rec = region_rec[[
            "wilayah",
            "kategori_rekomendasi",
            "jumlah_catatan",
            "jumlah_parameter",
            "parameter_dominan",
            "persentase_parameter_dominan",
            "parameter_perhatian",
            "tahun_catatan_terbanyak",
            "rekomendasi_berbasis_wilayah",
        ]].copy()
        display_rec = display_rec.rename(columns={
            "wilayah": "Wilayah",
            "kategori_rekomendasi": "Kategori Rekomendasi",
            "jumlah_catatan": "Jumlah Catatan Lokasi",
            "jumlah_parameter": "Jumlah Jenis Parameter",
            "parameter_dominan": "Parameter Dominan",
            "persentase_parameter_dominan": "% Parameter Dominan",
            "parameter_perhatian": "Parameter Perhatian",
            "tahun_catatan_terbanyak": "Tahun Catatan Terbanyak",
            "rekomendasi_berbasis_wilayah": "Rekomendasi Berbasis Wilayah",
        })
        display_rec["% Parameter Dominan"] = display_rec["% Parameter Dominan"].round(2)
        st.dataframe(display_rec, use_container_width=True, hide_index=True, height=360)
        chart_note(
            "Tabel ini memberikan rekomendasi yang lebih kontekstual karena mempertimbangkan wilayah, parameter dominan, keragaman parameter, serta keberadaan parameter perhatian seperti Arsenic, Fluoride, dan Nitrate."
        )

    st.subheader("Rekomendasi Edukatif per Parameter")
    rec_df = df_view["quality_parameter"].value_counts().reset_index()
    rec_df.columns = ["quality_parameter", "jumlah_catatan"]
    rec_df["rekomendasi_edukatif"] = rec_df["quality_parameter"].apply(recommendation_for_parameter)
    rec_df = rec_df.rename(columns={
        "quality_parameter": "Parameter Kualitas Air",
        "jumlah_catatan": "Jumlah Catatan Lokasi",
        "rekomendasi_edukatif": "Rekomendasi Edukatif",
    })
    st.dataframe(rec_df, use_container_width=True, hide_index=True)
    chart_note("Bagian ini tetap menampilkan saran umum per parameter agar pembaca memahami konteks setiap jenis isu kualitas air.")

    st.subheader("Tabel Detail Lokasi")
    display_cols = [
        "state_name", "district_name", "block_name", "panchayat_name",
        "village_name", "habitation_name", "quality_parameter", "year"
    ]
    detail_view = df_view[display_cols].copy().rename(columns={
        "state_name": "State",
        "district_name": "District",
        "block_name": "Block",
        "panchayat_name": "Panchayat",
        "village_name": "Village",
        "habitation_name": "Habitation",
        "quality_parameter": "Quality Parameter",
        "year": "Year",
    })
    st.dataframe(detail_view, use_container_width=True, height=430, hide_index=True)
    chart_note("Menampilkan rincian lokasi administratif yang tercatat pada dataset sesuai filter yang dipilih.")

    csv = detail_view.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Unduh data terfilter (CSV)",
        data=csv,
        file_name="water_quality_filtered_detail.csv",
        mime="text/csv",
    )


# --------------------------------------------------
# MAIN APP
# --------------------------------------------------
df = load_full_data()
if df.empty:
    st.error("Data tidak ditemukan. Pastikan file pada folder data tersedia.")
    st.stop()

st.markdown(
    """
    <div class="hero-card">
        <h1>💧 Dashboard Sebaran Isu Parameter Kualitas Air berdasarkan Wilayah</h1>
        <p>
            Dashboard ini dirancang untuk membantu masyarakat umum memahami jenis isu kualitas air yang tercatat pada berbagai wilayah di India.
            Fokus utamanya adalah melihat <b>jumlah catatan lokasi</b> berdasarkan <b>parameter</b>, <b>wilayah</b>, dan <b>tahun</b>.
            Dashboard ini bersifat <b>edukatif dan informatif</b>, bukan untuk menetapkan status hukum pencemaran.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="note-box">
        <b>Catatan penting:</b> jumlah catatan lokasi yang tinggi menunjukkan banyaknya lokasi yang tercatat dalam dataset,
        bukan otomatis menunjukkan wilayah dengan tingkat pencemaran paling parah. Dataset ini juga tidak memuat kadar pencemar,
        baku mutu, atau skor indeks kualitas air.
    </div>
    """,
    unsafe_allow_html=True,
)

filtered_df, top_n = get_filtered_data(df)
if filtered_df.empty:
    st.warning("Tidak ada data yang sesuai dengan filter saat ini. Silakan ubah pilihan filter di sidebar.")
    st.stop()

cc1, cc2, cc3 = st.columns(3)
with cc1:
    info_box("Fokus informasi", "Parameter dominan, wilayah dengan catatan terbanyak, tren tahunan, dan rincian lokasi.")
with cc2:
    info_box("Manfaat bagi masyarakat", "Membantu memahami isu kualitas air yang sering muncul di suatu wilayah sebagai bahan perhatian awal.")
with cc3:
    info_box("Batasan data", "Tidak digunakan untuk menyimpulkan kualitas air baik/buruk atau tingkat bahaya secara kuantitatif.")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📌 Ringkasan",
    "📈 Tren Tahunan",
    "🗺️ Analisis Wilayah",
    "🔍 Deep Dive Parameter",
    "📋 Detail & Rekomendasi",
])

with tab1:
    render_overview(filtered_df, top_n)

with tab2:
    render_trends(filtered_df)

with tab3:
    render_regional(filtered_df, top_n)

with tab4:
    render_parameter_focus(filtered_df, top_n)

with tab5:
    render_detail(filtered_df, top_n)

st.markdown("---")
st.caption(
    "Catatan batasan analisis: karena dataset tidak memuat koordinat geografis (latitude/longitude), dashboard ini tidak menampilkan peta titik lokasi. Oleh karena itu, sebaran wilayah disajikan melalui perbandingan antar-state, district, village, dan habitation."
)
