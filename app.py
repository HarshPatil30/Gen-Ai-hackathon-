import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from anomaly_detector import detect_anomalies
from bulletin_generator import generate_bulletin
from llm_advisor import get_advisory, get_executive_summary
import os
from datetime import datetime
import numpy as np

# Page config
st.set_page_config(
    page_title="EIDSS - Government Health Surveillance",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS - Government Health Portal Aesthetic
def load_css():
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'DM Sans', sans-serif;
    }
    
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #eef0f4;
    }

    [data-testid="stAppViewContainer"] {
        background-color: #eef0f4;
    }

    [data-testid="stSidebar"] {
        background-color: #1a2332;
        border-right: 1px solid #e1e5e9;
    }
    
    /* Hide default Streamlit UI elements */
    [data-testid="stToolbar"] { display: none; }
    [data-testid="stDecoration"] { display: none; }
    footer { display: none; }
    header { display: none; }
    .viewerBadge_container__1QSob { display: none; }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f8f9fa;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #cbd2d9;
        border-radius: 3px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #9ca3af;
    }
    
    /* Header styling */
    .header-bar {
        background-color: #1a2332;
        color: white;
        padding: 16px 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin: -16px -16px 24px -16px;
        border-bottom: 1px solid #0f1419;
    }
    
    .header-left {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .header-title {
        font-size: 24px;
        font-weight: 700;
        color: white;
        letter-spacing: 1px;
    }
    
    .header-subtitle {
        font-size: 12px;
        color: #cbd2d9;
        letter-spacing: 0.5px;
    }
    
    .header-right {
        text-align: right;
        font-size: 12px;
        color: #cbd2d9;
    }
    
    .header-right strong {
        color: white;
    }
    
    /* Sidebar sections */
    .sidebar-section-label {
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
        color: #6b7280;
        letter-spacing: 0.5px;
        margin-top: 20px;
        margin-bottom: 12px;
        border-bottom: 1px solid #e1e5e9;
        padding-bottom: 8px;
    }
    
    .sidebar-section-label:first-child {
        margin-top: 0;
    }
    
    /* File uploader */
    .uploader-box {
        border: 2px dashed #cbd2d9;
        border-radius: 6px;
        padding: 16px;
        text-align: center;
        background-color: #f3f4f6;
        color: #6b7280;
        font-size: 13px;
        margin-bottom: 12px;
    }
    
    /* Card styling */
    .card {
        background-color: #f5f6fa;
        border: 1px solid #e1e5e9;
        border-radius: 6px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
        transition: all 0.2s ease;
    }
    
    .card:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
        transform: translateY(-1px);
    }
    
    .card-border-high {
        border-left: 4px solid #C0392B;
    }
    
    .card-border-amber {
        border-left: 4px solid #E67E22;
    }
    
    .card-border-safe {
        border-left: 4px solid #27AE60;
    }
    
    /* District card */
    .district-card {
        background-color: #f5f6fa;
        border: 1px solid #e1e5e9;
        border-radius: 6px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
        transition: all 0.2s ease;
    }
    
    .district-card:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
        transform: translateY(-1px);
    }
    
    .district-name {
        font-weight: 600;
        font-size: 14px;
        color: #1a2332;
    }
    
    .district-state {
        font-size: 11px;
        color: #9ca3af;
    }
    
    .district-prob {
        font-size: 32px;
        font-weight: 700;
        margin: 12px 0 8px 0;
    }
    
    .district-prob-high {
        color: #C0392B;
    }
    
    .district-prob-amber {
        color: #E67E22;
    }
    
    .district-prob-safe {
        color: #27AE60;
    }
    
    .syndrome-tags {
        display: flex;
        gap: 6px;
        margin-top: 8px;
        flex-wrap: wrap;
    }
    
    .syndrome-tag {
        display: inline-block;
        padding: 3px 8px;
        background-color: #f3f4f6;
        color: #374151;
        border-radius: 3px;
        font-size: 11px;
        font-weight: 500;
    }
    
    .syndrome-tag.flagged {
        background-color: #fee2e2;
        color: #7f1d1d;
    }
    
    /* Tabs */
    .tab-row {
        display: flex;
        gap: 24px;
        border-bottom: 2px solid #e1e5e9;
        margin-bottom: 24px;
        padding-bottom: 0;
    }
    
    .tab-item {
        padding: 12px 0;
        font-size: 14px;
        font-weight: 600;
        color: #6b7280;
        cursor: pointer;
        border-bottom: 2px solid transparent;
        transition: all 0.2s ease;
    }
    
    .tab-item:hover {
        color: #1a2332;
    }
    
    .tab-item.active {
        color: #C0392B;
        border-bottom-color: #C0392B;
    }
    
    /* Summary bar */
    .summary-bar {
        background-color: #f5f6fa;
        border: 1px solid #e1e5e9;
        border-bottom: 2px solid #e1e5e9;
        border-radius: 0;
        padding: 12px 16px;
        margin-bottom: 20px;
        font-size: 13px;
        color: #374151;
    }
    
    .summary-bar strong {
        color: #1a2332;
        font-weight: 600;
    }
    
    /* Section titles */
    .section-title {
        font-size: 16px;
        font-weight: 600;
        color: #1a2332;
        margin: 24px 0 16px 0;
        border-bottom: 1px solid #e1e5e9;
        padding-bottom: 8px;
    }
    
    /* Alert card */
    .alert-item {
        background-color: #f5f6fa;
        border-left: 4px solid;
        border-radius: 4px;
        padding: 12px;
        margin-bottom: 8px;
        font-size: 13px;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
    }
    
    .alert-item-high {
        border-left-color: #C0392B;
        background-color: #fef2f2;
    }
    
    .alert-item-amber {
        border-left-color: #E67E22;
        background-color: #fffbf0;
    }
    
    .alert-item-safe {
        border-left-color: #27AE60;
        background-color: #f0fdf4;
    }
    
    .alert-header {
        font-weight: 600;
        color: #1a2332;
        margin-bottom: 4px;
    }
    
    .alert-detail {
        color: #6b7280;
        font-size: 12px;
    }
    
    /* Buttons */
    .stButton > button {
        width: 100%;
        background-color: #C0392B;
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 4px;
        padding: 10px 16px;
        font-size: 13px;
        transition: all 0.2s ease;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stButton > button:hover {
        background-color: #a93226;
    }
    
    /* Sliders */
    .stSlider > div > div {
        color: #C0392B;
    }
    
    /* Checkboxes */
    .stCheckbox {
        font-size: 13px;
    }
    
    /* Data table */
    [data-testid="stDataFrame"] {
        background-color: #f5f6fa;
        border-radius: 4px;
    }
    
    [data-testid="stDataFrame"] th {
        background-color: #f3f4f6;
        color: #1a2332;
        font-weight: 600;
        border: 1px solid #e1e5e9;
    }
    
    [data-testid="stDataFrame"] td {
        border: 1px solid #e1e5e9;
        padding: 8px;
    }
    
    [data-testid="stDataFrame"] tr:hover td {
        background-color: #f9fafb;
    }
    
    .highlight-row td {
        background-color: #fef2f2;
    }
    
    /* Forecast box */
    .forecast-box {
        background-color: #f5f6fa;
        border: 1px solid #e1e5e9;
        border-left: 4px solid #C0392B;
        border-radius: 4px;
        padding: 16px;
        margin-top: 16px;
    }
    
    .forecast-title {
        font-weight: 600;
        color: #1a2332;
        margin-bottom: 12px;
        font-size: 14px;
    }
    
    .forecast-item {
        font-size: 13px;
        color: #374151;
        margin-bottom: 8px;
        padding: 6px 0;
        border-bottom: 1px solid #e1e5e9;
    }
    
    .forecast-item:last-child {
        border-bottom: none;
        margin-bottom: 0;
    }
    
    .forecast-disclaimer {
        font-size: 11px;
        color: #9ca3af;
        font-style: italic;
        margin-top: 12px;
    }
    
    /* Badge */
    .probability-badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 600;
    }
    
    .badge-high {
        background-color: #fee2e2;
        color: #7f1d1d;
    }
    
    .badge-amber {
        background-color: #fef3c7;
        color: #92400e;
    }
    
    .badge-safe {
        background-color: #dbeafe;
        color: #0c2340;
    }
    
    /* Info text */
    .info-text {
        font-size: 12px;
        color: #6b7280;
        margin: 12px 0;
    }
    
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

load_css()

# Data quality calculation function
def calculate_data_quality(df):
    """
    Calculate data quality metrics for the dataset.
    Returns: overall_score (0-100), district_quality dict, has_warnings
    """
    syndromes = ['ILI_cases', 'Diarrhoea_cases', 'Fever_cases', 'Rash_cases']
    
    # Calculate overall data completeness
    total_cells = len(df) * len(syndromes)
    non_zero_cells = sum(df[syndromes].gt(0).sum())
    completeness = (non_zero_cells / total_cells * 100) if total_cells > 0 else 0
    
    # Calculate per-district quality
    district_quality = {}
    for district in df['District'].unique():
        district_data = df[df['District'] == district][syndromes]
        district_completeness = (district_data.gt(0).sum().sum() / (len(district_data) * len(syndromes)) * 100)
        district_quality[district] = district_completeness
    
    # Overall score (weighted by completeness and consistency)
    overall_score = int(completeness)
    has_warnings = completeness < 70
    
    return overall_score, district_quality, has_warnings

# Initialize session state
if 'selected_tab' not in st.session_state:
    st.session_state.selected_tab = "Overview"

if 'selected_trend_district' not in st.session_state:
    st.session_state.selected_trend_district = None

# Sidebar controls
with st.sidebar:
    st.markdown('<div class="sidebar-section-label">📁 Data Source</div>', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader("Upload CSV", type="csv", label_visibility="collapsed")
    
    # Load data
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        file_indicator = uploaded_file.name
    else:
        df = pd.read_csv('surveillance_ready.csv')
        file_indicator = "surveillance_ready.csv"
    
    # Extract dynamic data
    districts_list = sorted(df["District"].unique().tolist())
    week_min = int(df["Week"].min())
    week_max = int(df["Week"].max())
    
    # Run anomaly detection
    if 'last_uploaded_file' not in st.session_state or st.session_state.last_uploaded_file != file_indicator:
        with st.spinner("Processing data..."):
            st.session_state.anomaly_results = detect_anomalies(df)
            st.session_state.last_uploaded_file = file_indicator
    
    st.markdown(f'<div class="info-text">{file_indicator}<br>{len(districts_list)} districts | Weeks {week_min}-{week_max}</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="sidebar-section-label">🗓️ Time Period</div>', unsafe_allow_html=True)
    selected_week = st.slider("Week", min_value=week_min, max_value=week_max, value=week_max, label_visibility="collapsed")
    
    st.markdown('<div class="sidebar-section-label">🏘️ Districts</div>', unsafe_allow_html=True)
    selected_districts = st.multiselect("Select districts", districts_list, default=districts_list, label_visibility="collapsed")
    if not selected_districts:
        selected_districts = districts_list
    
    st.markdown('<div class="sidebar-section-label">📋 Actions</div>', unsafe_allow_html=True)
    gen_bulletin_button = st.button("Generate Bulletin", use_container_width=True)

# HEADER
st.markdown("""
<div class="header-bar">
    <div class="header-left">
        <div style="font-size: 24px;">🔴</div>
        <div>
            <div class="header-title">EIDSS</div>
            <div class="header-subtitle">Epidemic Intelligence & Disease Surveillance System</div>
        </div>
    </div>
    <div class="header-right">
        <strong>Week """ + str(selected_week) + """</strong><br>
        """ + datetime.now().strftime("%B %d, %Y") + """
    </div>
</div>
""", unsafe_allow_html=True)

# Get data for selected week
week_data = st.session_state.anomaly_results[
    st.session_state.anomaly_results['Week'] == selected_week
].copy()

# Filter by selected districts
week_data = week_data[week_data['District'].isin(selected_districts)]

syndromes = ['ILI_cases', 'Diarrhoea_cases', 'Fever_cases', 'Rash_cases']
syndrome_names = {'ILI_cases': 'ILI', 'Diarrhoea_cases': 'Diarrhoea', 'Fever_cases': 'Fever', 'Rash_cases': 'Rash'}

# TAB SELECTION
col_tab1, col_tab2, col_tab3 = st.columns(3)

with col_tab1:
    if st.button("Overview", key="tab_overview", use_container_width=True):
        st.session_state.selected_tab = "Overview"

with col_tab2:
    if st.button("Trend Analysis", key="tab_trends", use_container_width=True):
        st.session_state.selected_tab = "Trend Analysis"

with col_tab3:
    if st.button("Alerts & Bulletins", key="tab_alerts", use_container_width=True):
        st.session_state.selected_tab = "Alerts & Bulletins"

st.markdown("---")

# ============= TAB 1: OVERVIEW =============
if st.session_state.selected_tab == "Overview":
    
    # Summary bar
    flagged_cols = [col for col in week_data.columns if col.endswith('_flagged')]
    active_alerts = len(week_data[week_data[flagged_cols].any(axis=1)])
    
    probs = []
    for col in week_data.columns:
        if col.endswith('_prob'):
            probs.extend(week_data[col].values)
    max_prob = max(probs) if probs else 0
    
    max_prob_district = "None"
    if max_prob > 0:
        for _, row in week_data.iterrows():
            for syndrome in syndromes:
                prob_col = syndrome.split('_')[0] + '_prob'
                if row[prob_col] == max_prob:
                    max_prob_district = row['District']
                    break
    
    st.markdown(f"""
    <div class="summary-bar">
    <strong>Week {selected_week}</strong> | <strong>{len(selected_districts)} Districts</strong> | 
    <strong>{active_alerts} Active Alerts</strong> | 
    Highest Risk: <strong>{max_prob_district} ({max_prob*100:.0f}%)</strong>
    </div>
    """, unsafe_allow_html=True)
    
    # District cards grid
    st.markdown('<div class="section-title">District Risk Assessment</div>', unsafe_allow_html=True)
    
    cols = st.columns(3)
    col_idx = 0
    
    for district in selected_districts:
        district_row = week_data[week_data['District'] == district]
        
        if len(district_row) > 0:
            district_row = district_row.iloc[0]
            probs = [district_row.get(f'{syn.split("_")[0]}_prob', 0) for syn in syndromes]
            max_prob = max(probs)
            
            if max_prob > 0.6:
                color_class = "high"
                border_class = "card-border-high"
            elif max_prob > 0.3:
                color_class = "amber"
                border_class = "card-border-amber"
            else:
                color_class = "safe"
                border_class = "card-border-safe"
            
            # Syndrome flags
            syndrome_html = ""
            for syndrome in syndromes:
                flag_col = syndrome.split('_')[0] + '_flagged'
                is_flagged = district_row[flag_col]
                flagged_class = "flagged" if is_flagged else ""
                syndrome_html += f'<span class="syndrome-tag {flagged_class}">{syndrome_names[syndrome]}</span>'
            
            with cols[col_idx]:
                st.markdown(f"""
                <div class="district-card {border_class}">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                        <div class="district-name">{district}</div>
                        <div class="district-state">Karnataka</div>
                    </div>
                    <div class="district-prob district-prob-{color_class}">{max_prob*100:.0f}%</div>
                    <div class="syndrome-tags">{syndrome_html}</div>
                </div>
                """, unsafe_allow_html=True)
            
            col_idx = (col_idx + 1) % 3
    
    st.markdown("---")
    
    # Outbreak heatmap
    st.markdown('<div class="section-title">Syndrome Risk Matrix — Week ' + str(selected_week) + '</div>', unsafe_allow_html=True)
    
    heatmap_data = []
    heatmap_districts = []
    
    for district in selected_districts:
        district_row = week_data[week_data['District'] == district]
        if len(district_row) > 0:
            district_row = district_row.iloc[0]
            heatmap_districts.append(district)
            probs = [
                district_row.get('ILI_prob', 0),
                district_row.get('Diarrhoea_prob', 0),
                district_row.get('Fever_prob', 0),
                district_row.get('Rash_prob', 0)
            ]
            heatmap_data.append(probs)
    
    if heatmap_data:
        heatmap_array = np.array(heatmap_data).T
        
        fig_hm = go.Figure(data=go.Heatmap(
            z=heatmap_array,
            x=heatmap_districts,
            y=['ILI', 'Diarrhoea', 'Fever', 'Rash'],
            colorscale=[[0, '#ffffff'], [0.3, '#fef3c7'], [0.7, '#fecaca'], [1, '#C0392B']],
            text=np.round(heatmap_array * 100, 0).astype(int),
            texttemplate='%{text}%',
            textfont={"size": 12, "color": "#1a2332"},
            hovertemplate='<b>%{y}</b><br>%{x}<br>Probability: %{z:.1%}<extra></extra>',
            colorbar=dict(title="Risk", tickformat=".0%")
        ))
        
        fig_hm.update_layout(
            template="plotly_white",
            paper_bgcolor="white",
            plot_bgcolor="white",
            font=dict(family="DM Sans", color="#1a2332", size=12),
            height=350,
            margin=dict(l=100, r=80, t=20, b=60),
            xaxis=dict(side="bottom"),
            yaxis=dict(side="left")
        )
        
        st.plotly_chart(fig_hm, use_container_width=True)

# ============= TAB 2: TREND ANALYSIS =============
elif st.session_state.selected_tab == "Trend Analysis":
    
    # District selector tabs
    st.markdown('<div class="section-title">Select District</div>', unsafe_allow_html=True)
    
    trend_cols = st.columns(len(selected_districts))
    
    for idx, district in enumerate(selected_districts):
        with trend_cols[idx]:
            if st.button(district[:15], key=f"trend_{district}", use_container_width=True):
                st.session_state.selected_trend_district = district
    
    if st.session_state.selected_trend_district is None and selected_districts:
        st.session_state.selected_trend_district = selected_districts[0]
    
    selected_trend_district = st.session_state.selected_trend_district
    
    # Chart
    st.markdown("---")

    chart_data = st.session_state.anomaly_results[
        st.session_state.anomaly_results['District'] == selected_trend_district
    ].sort_values('Week')

    fig_trend = go.Figure()

    line_colors = {
        'ILI_cases': '#2471A3',
        'Diarrhoea_cases': '#E67E22',
        'Fever_cases': '#C0392B',
        'Rash_cases': '#27AE60'
    }
    
    for syndrome in syndromes:
        fig_trend.add_trace(go.Scatter(
            x=chart_data['Week'],
            y=chart_data[syndrome],
            mode='lines+markers',
            name=syndrome_names[syndrome],
            line=dict(color=line_colors[syndrome], width=2),
            marker=dict(size=8)
        ))
        
        # Add anomaly markers
        flag_col = syndrome.split('_')[0] + '_flagged'
        flagged_data = chart_data[chart_data[flag_col] == True]
        
        if len(flagged_data) > 0:
            fig_trend.add_trace(go.Scatter(
                x=flagged_data['Week'],
                y=flagged_data[syndrome],
                mode='markers',
                name=f'{syndrome_names[syndrome]} Alert',
                marker=dict(size=12, color=line_colors[syndrome], symbol='circle', line=dict(width=2, color='white')),
                showlegend=False
            ))
    
    # Add surveillance period shading
    fig_trend.add_vrect(x0=14, x1=16.5, fillcolor="rgba(192, 57, 43, 0.08)", layer="below", line_width=0, annotation_text="Surveillance Period", annotation_position="top left")
    
    fig_trend.update_layout(
        title=f"{selected_trend_district} — Weekly Syndrome Cases",
        xaxis_title="Week",
        yaxis_title="Cases",
        template="plotly_white",
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="DM Sans", color="#1a2332", size=11),
        hovermode='x unified',
        height=450,
        margin=dict(l=60, r=20, t=60, b=60)
    )
    
    fig_trend.update_xaxes(gridcolor="#e1e5e9", zeroline=False)
    fig_trend.update_yaxes(gridcolor="#e1e5e9", zeroline=False)
    
    st.plotly_chart(fig_trend, use_container_width=True)
    
    
    
    # Forecast
    recent = chart_data.tail(4)
    if len(recent) >= 2:
        st.markdown("""
        <div class="forecast-box">
            <div class="forecast-title">📈 Trend Forecast</div>
        """, unsafe_allow_html=True)
        
        for syndrome in syndromes:
            x = recent['Week'].values
            y = recent[syndrome].values
            coeffs = np.polyfit(x, y, 1)
            
            pred_w17 = int(coeffs[1] + coeffs[0] * 17)
            pred_w18 = int(coeffs[1] + coeffs[0] * 18)
            
            st.markdown(f"""
            <div class="forecast-item">
            <strong>{syndrome_names[syndrome]}:</strong> Week 17 → ~{pred_w17} cases | Week 18 → ~{pred_w18} cases
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("""
            <div class="forecast-disclaimer">
            Based on linear trend of last 4 weeks. For indicative purposes only.
            </div>
        </div>
        """, unsafe_allow_html=True)

# ============= TAB 3: ALERTS & BULLETINS =============
elif st.session_state.selected_tab == "Alerts & Bulletins":
    
    # AI-Generated Executive Summary
    flagged_cols_check = [col for col in week_data.columns if col.endswith('_flagged')]
    flagged_week_summary = week_data[week_data[flagged_cols_check].any(axis=1)].copy()
    
    if len(flagged_week_summary) > 0:
        try:
            # Build structured flagged list for the LLM
            flagged_list = []
            for _, row in flagged_week_summary.iterrows():
                for syndrome in syndromes:
                    flag_col = syndrome.split('_')[0] + '_flagged'
                    prob_col = syndrome.split('_')[0] + '_prob'
                    if row.get(flag_col):
                        flagged_list.append({
                            'district': row['District'],
                            'syndrome': syndrome_names[syndrome],
                            'cases': int(row[syndrome]),
                            'prob': float(row[prob_col])
                        })

            summary_text = get_executive_summary(flagged_list, selected_week)

            if not summary_text:
                summary_text = f"Week {selected_week} shows increased disease activity across {len(flagged_week_summary)} district(s). Immediate surveillance enhancement and public health measures are recommended for high-risk districts."

            st.markdown(f"""
            <div class="card card-border-high" style="margin-bottom: 24px;">
                <div style="font-size: 13px; font-weight: 600; color: #1a2332; margin-bottom: 8px;">📊 AI-Generated Executive Summary</div>
                <div style="font-size: 13px; line-height: 1.6; color: #374151; margin-bottom: 8px; font-style: italic;">
                    {summary_text}
                </div>
                <div style="font-size: 11px; color: #9ca3af;">Generated by llama3.2 via Ollama</div>
            </div>
            """, unsafe_allow_html=True)
        except Exception as e:
            st.error(f"AI summary error: {e}")
    
    col_alerts, col_bulletin = st.columns([0.6, 0.4])
    
    with col_alerts:
        st.markdown('<div class="section-title">Active Alerts</div>', unsafe_allow_html=True)
        
        flagged_cols = [col for col in week_data.columns if col.endswith('_flagged')]
        flagged_week_data = week_data[week_data[flagged_cols].any(axis=1)].copy()
        
        if len(flagged_week_data) > 0:
            alerts = []
            for _, row in flagged_week_data.iterrows():
                for syndrome in syndromes:
                    flag_col = syndrome.split('_')[0] + '_flagged'
                    prob_col = syndrome.split('_')[0] + '_prob'
                    
                    if row[flag_col]:
                        prob = row[prob_col]
                        alerts.append({
                            'severity': 'high' if prob > 0.6 else ('amber' if prob > 0.3 else 'safe'),
                            'district': row['District'],
                            'syndrome': syndrome_names[syndrome],
                            'cases': int(row[syndrome]),
                            'prob': prob,
                            'week': selected_week
                        })
            
            alerts.sort(key=lambda x: x['prob'], reverse=True)
            
            for alert in alerts:
                prob_label = f"{alert['prob']*100:.0f}%"
                badge_class = f"badge-{alert['severity']}"
                
                st.markdown(f"""
                <div class="alert-item alert-item-{alert['severity']}">
                    <div class="alert-header">{alert['district']} • {alert['syndrome']}</div>
                    <div class="alert-detail">
                    Week {alert['week']} • {alert['cases']} cases • 
                    <span class="probability-badge {badge_class}">{prob_label}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("✅ No active alerts for this week")
    
    with col_bulletin:
        st.markdown('<div class="section-title">Generate Bulletin</div>', unsafe_allow_html=True)
        
        bulletin_week = st.number_input("Week", value=selected_week, min_value=week_min, max_value=week_max, label_visibility="collapsed")
        
        st.markdown('<div class="sidebar-section-label" style="margin: 12px 0;">Include Districts</div>', unsafe_allow_html=True)
        
        bulletin_districts = st.multiselect("Districts", selected_districts, default=selected_districts, label_visibility="collapsed")
        
        st.markdown("")
        
        if st.button("Generate Bulletin", use_container_width=True, type="primary"):
            with st.spinner(f"Generating bulletin for Week {bulletin_week}..."):
                try:
                    filename = generate_bulletin(bulletin_week)
                    
                    if filename and os.path.exists(filename):
                        with open(filename, 'rb') as f:
                            doc_bytes = f.read()
                        
                        st.success(f"✅ Bulletin generated for Week {bulletin_week}")
                        
                        st.download_button(
                            label=f"📥 Download: {filename}",
                            data=doc_bytes,
                            file_name=filename,
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            use_container_width=True
                        )
                    else:
                        st.error("Failed to generate bulletin")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; font-size: 11px; color: #6b7280; padding: 16px 0;">
EIDSS • Epidemic Intelligence & Disease Surveillance System | Ministry of Health | Government of India
</div>
""", unsafe_allow_html=True)
