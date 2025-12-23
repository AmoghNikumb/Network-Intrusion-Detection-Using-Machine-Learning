"""
Threat Console - Real-time Threat Analysis and Prediction
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.inference import NIDSInference, generate_synthetic_traffic
from shared.llm import SecurityAssistant
from shared.utils import (check_authentication, check_admin, add_detection,
                         get_severity_emoji, log_audit_event)
from shared.pcap_runner import run_script, load_capture_csv, find_project_root
from shared.csv_encoder import validate_capture_csv, print_capture_report, encode_csv_for_model

# --- DEFINITIONS FOR PREPROCESSING (Using known values for feature stability) ---
RAW_COLUMNS = [
    'duration', 'protocol_type', 'service', 'flag', 'src_bytes',
    'dst_bytes', 'land', 'wrong_fragment', 'urgent', 'hot',
    'num_failed_logins', 'logged_in', 'num_compromised', 'root_shell',
    'su_attempted', 'num_root', 'num_file_creations', 'num_shells',
    'num_access_files', 'count', 'srv_count', 'serror_rate',
    'srv_serror_rate', 'rerror_rate', 'srv_rerror_rate', 'same_srv_rate',
    'diff_srv_rate', 'srv_diff_host_rate', 'dst_host_count',
    'dst_host_srv_count'
]
CATEGORICAL_COLS = ['protocol_type', 'service', 'flag']
TOTAL_EXPECTED_FEATURES = 122
# --- END OF DEFINITIONS ---


# Check authentication
if not check_authentication():
    st.error(" Please log in to access this page")
    st.stop()

if not check_admin():
    st.error("Admin access required")
    st.stop()

st.title(" Threat Console")
st.markdown("### Real-Time Threat Detection & Analysis")

# Initialize inference engine and LLM assistant
if 'inference_engine' not in st.session_state:
    st.session_state.inference_engine = NIDSInference()
    st.session_state.llm_assistant = SecurityAssistant()

# Initialize state for persistent mitigation display
if 'current_mitigation_output' not in st.session_state:
    st.session_state.current_mitigation_output = ""

# Tabs for different views
tab1, tab2, tab3 = st.tabs([" Live Detection", " Predictions Table", " Test with Sample Data"])

# TAB 1: Live Detection (Unchanged)
with tab1:
    st.subheader(" Real-Time Detection Engine")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("**Upload Network Traffic Data (CSV format)**")
        uploaded_file = st.file_uploader(
            "Select NSL-KDD formatted CSV file",
            type=['csv'],
            help="Upload CSV with NSL-KDD features (122 columns)"
        )
        
        if uploaded_file:
            try:
                # Read uploaded data
                data = pd.read_csv(uploaded_file)
                st.success(f"[OK] Loaded {len(data)} network flows")
                
                # Show preview
                with st.expander(" Data Preview"):
                    st.dataframe(data.head(10), use_container_width=True)
                
                # Analyze button
                if st.button(" Analyze Traffic", type="primary"):
                    with st.spinner(" Analyzing network traffic..."):
                        # Make predictions
                        predictions = st.session_state.inference_engine.batch_predict(data)
                        
                        # Add to session state
                        for pred in predictions:
                            add_detection(pred)
                        
                        # Show results
                        st.success(f"[OK] Analysis complete! Detected {len(predictions)} flows")
                        
                        # Summary stats
                        attack_counts = {}
                        for pred in predictions:
                            attack_type = pred['attack_type']
                            attack_counts[attack_type] = attack_counts.get(attack_type, 0) + 1
                        
                        st.markdown("**Detection Summary:**")
                        for attack_type, count in attack_counts.items():
                            emoji = get_severity_emoji(pred.get('severity', 'Low'))
                            st.write(f"{emoji} **{attack_type}**: {count} instances")
                
            except Exception as e:
                st.error(f" Error processing file: {e}")
        # --- Live capture integration ---
        st.markdown("---")
        with st.expander(" Run Live Capture (local)"):
            st.write("This will run the local PacketSniffer scripts located in the `PacketSniffer/` folder.")
            project_root = find_project_root(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            capture_script = os.path.join(project_root, "PacketSniffer", "41_packet_capture.py")
            process_script = os.path.join(project_root, "PacketSniffer", "process_model.py")
            csv_path = os.path.join(project_root, "PacketSniffer", "nslkdd_live_capture.csv")

            st.markdown("**Notes:** Run Streamlit as Administrator to allow live capture on Windows. Ensure `tshark` (Wireshark) is installed and on PATH.")

            col_run1, col_run2, col_run3 = st.columns([1,1,1])

            with col_run1:
                if st.button(" Run Capture (PacketSniffer/41_packet_capture.py)"):
                    with st.spinner("Capturing packets (this may take time)..."):
                        code, out, err = run_script(capture_script, cwd=os.path.join(project_root, "PacketSniffer"), timeout=900)
                        if code == 0:
                            st.success("[OK] Capture script finished")
                            st.text(out)
                        else:
                            st.error(f"Capture script returned code {code}")
                            if out:
                                st.text(out)
                            if err:
                                st.text(err)

            with col_run2:
                if st.button(" Run Processing (process_model.py)"):
                    with st.spinner("Running model processing on captured CSV..."):
                        code, out, err = run_script(process_script, cwd=os.path.join(project_root, "PacketSniffer"), timeout=300)
                        if code == 0:
                            st.success("[OK] Processing finished")
                            st.text(out)
                        else:
                            st.error(f"Processing script returned code {code}")
                            if out:
                                st.text(out)
                            if err:
                                st.text(err)

            with col_run3:
                if st.button(" Load CSV & Analyze"):
                    try:
                        df = load_capture_csv(csv_path)
                        
                        # Validate capture quality
                        validation = validate_capture_csv(csv_path)
                        report = print_capture_report(validation)
                        
                        st.info(report)
                        
                        if not validation.get('is_real'):
                            st.warning(" Capture may contain synthetic/placeholder data. For real traffic capture, run this on a machine with live network traffic.")
                        
                        st.success(f"[OK] Loaded {len(df)} flows from capture CSV")
                        with st.expander(" Capture Preview (first 3 rows)"):
                            st.dataframe(df.head(3), use_container_width=True)

                        with st.spinner("Encoding categorical features and analyzing captured flows..."):
                            # Encode categorical features for model
                            df_encoded, enc_metadata = encode_csv_for_model(df)
                            st.info(f"Encoded to {enc_metadata['output_columns']} numeric features")
                            
                            preds = st.session_state.inference_engine.batch_predict(df_encoded)
                            for p in preds:
                                add_detection(p)
                        st.success(f"[OK] Analysis complete ({len(preds)} flows). Detections appended to history.")
                        
                        # Store predictions for graphical analysis
                        st.session_state['latest_capture_predictions'] = preds
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to load or analyze CSV: {e}")
                        import traceback
                        st.text(traceback.format_exc())
    
    with col2:
        st.markdown("**Quick Stats**")
        total_detections = len(st.session_state.get('detections', []))
        recent_high = len([d for d in st.session_state.get('detections', [])[-20:] 
                          if d['severity'] == 'High'])
        
        st.metric("Total Detections", total_detections)
        st.metric("Recent High Severity", recent_high, delta="Last 20")
        
        st.markdown("---")
        st.info("""
        **Expected Format:**
        NSL-KDD dataset features including:
        - duration, protocol_type, service
        - src_bytes, dst_bytes
        - flag, logged_in, count
        - And other 122 features
        """)

    # Graphical Analysis Section (After Live Capture)
    if 'latest_capture_predictions' in st.session_state and st.session_state['latest_capture_predictions']:
        st.markdown("---")
        st.subheader("📊 Live Capture Analysis Dashboard")
        
        predictions = st.session_state['latest_capture_predictions']
        pred_df = pd.DataFrame(predictions)
        
        # Top metrics
        st.markdown("**Capture Statistics:**")
        col_metric1, col_metric2, col_metric3 = st.columns(3)
        
        with col_metric1:
            total_flows = len(pred_df)
            st.metric("Total Flows", total_flows)
        
        with col_metric2:
            attack_flows = len(pred_df[pred_df['attack_type'] != 'Normal'])
            st.metric("Attack Flows", attack_flows, delta=f"{attack_flows/total_flows*100:.1f}%")
        
        with col_metric3:
            high_severity = len(pred_df[pred_df['severity'] == 'High'])
            st.metric("High Severity", high_severity)
        
        # Confidence metrics are intentionally not displayed
        
        st.markdown("---")
        
        # Charts Row 1
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.markdown("**Attack Type Distribution**")
            attack_counts = pred_df['attack_type'].value_counts()
            
            if len(attack_counts) > 0:
                fig_pie = go.Figure(data=[go.Pie(
                    labels=attack_counts.index,
                    values=attack_counts.values,
                    hole=0.4,
                    marker_colors=['#ff4444', '#ffaa00', '#44ff44', '#0088ff', '#aa44ff']
                )])
                fig_pie.update_layout(
                    height=350,
                    margin=dict(t=30, b=0, l=0, r=0),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white')
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("No attack data")
        
        with col_chart2:
            st.markdown("**Severity Breakdown**")
            severity_counts = pred_df['severity'].value_counts()
            
            if len(severity_counts) > 0:
                severity_order = ['High', 'Medium', 'Low', 'Safe']
                severity_counts = severity_counts.reindex([s for s in severity_order if s in severity_counts.index])
                
                color_map = {'High': '#ff4444', 'Medium': '#ffaa00', 'Low': '#44ff44', 'Safe': '#00aa00'}
                colors = [color_map.get(sev, '#cccccc') for sev in severity_counts.index]
                
                fig_bar = go.Figure(data=[go.Bar(
                    x=severity_counts.index,
                    y=severity_counts.values,
                    marker_color=colors
                )])
                fig_bar.update_layout(
                    height=350,
                    showlegend=False,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white'),
                    xaxis_title="Severity",
                    yaxis_title="Count"
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("No severity data")
        
        st.markdown("---")
        
        # Charts Row 2
        col_chart3, col_chart4 = st.columns(2)
        
        with col_chart4:
            st.markdown("**Attack Type vs Severity**")
            
            # Create contingency data
            attack_severity = pd.crosstab(pred_df['attack_type'], pred_df['severity'])
            
            fig_heatmap = go.Figure(data=go.Heatmap(
                z=attack_severity.values,
                x=attack_severity.columns,
                y=attack_severity.index,
                colorscale='Reds',
                hoverongaps=False
            ))
            fig_heatmap.update_layout(
                height=350,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig_heatmap, use_container_width=True)
        
        st.markdown("---")
        
        # Detailed table (confidence column removed)
        st.markdown("**Captured Flows Details**")
        display_df = pred_df[['timestamp', 'attack_type', 'severity']].copy()
        display_df['emoji'] = display_df['severity'].apply(get_severity_emoji)
        display_df = display_df[['emoji', 'timestamp', 'attack_type', 'severity']]
        display_df.columns = ['', 'Timestamp', 'Attack Type', 'Severity']
        st.dataframe(display_df, use_container_width=True, height=400)
        
        st.markdown("---")
        
        # Summary statistics
        st.markdown("**Summary Statistics**")
        col_sum1, col_sum2 = st.columns(2)
        
        with col_sum1:
            st.markdown("**Attack Type Count:**")
            for attack, count in attack_counts.items():
                st.write(f"• {attack}: {count}")
        
        with col_sum2:
            st.markdown("**Severity Count:**")
            for severity, count in severity_counts.items():
                emoji = get_severity_emoji(severity)
                st.write(f"{emoji} {severity}: {count}")
        
        # Detailed selection & LLM mitigation (Live Capture) - mirror Test Data tab behavior
        st.markdown("---")
        st.subheader(" Live Capture: Detailed Flow & Mitigation")

        # Map the predictions list to indices for the selectbox
        live_selected_idx = st.selectbox(
            "Select flow for detailed view and mitigation",
            range(len(predictions)),
            format_func=lambda x: f"{predictions[x]['timestamp']} - {predictions[x]['attack_type']}",
            key='live_select_box'
        )

        if live_selected_idx is not None:
            live_selected = predictions[live_selected_idx]

            col_live_detail1, col_live_detail2 = st.columns([1, 1])

            with col_live_detail1:
                st.markdown(f"""
                **Detection Details:**
                - **Attack Type**: {get_severity_emoji(live_selected['severity'])} {live_selected['attack_type']}
                - **Severity**: {live_selected['severity']}
                - **Timestamp**: {live_selected['timestamp']}
                - **Prediction ID**: {live_selected.get('prediction_id', 'N/A')}
                """)

                # Get description
                description = st.session_state.inference_engine.get_attack_description(
                    live_selected['attack_type']
                )
                st.info(f"**About this attack:**\n{description}")

            with col_live_detail2:
                st.markdown("** AI-Powered Mitigation Steps**")

                if st.button("Generate Recommendations", key=f"gen_rec_live_{live_selected_idx}"):
                    if live_selected['attack_type'] != 'Normal':
                        with st.spinner(" Consulting security AI..."):
                            mitigation = st.session_state.llm_assistant.get_mitigation_steps(
                                live_selected['attack_type'], row_data=live_selected
                            )
                            # Store the output persistently (shared state used across tabs)
                            st.session_state['current_mitigation_output'] = mitigation

                            # Log action
                            log_audit_event(
                                action="Generated Mitigation (Live Capture)",
                                user=st.session_state.get('username', 'admin'),
                                details=f"Attack: {live_selected['attack_type']}",
                                severity="INFO"
                            )
                            st.rerun()
                    else:
                        st.session_state['current_mitigation_output'] = "No mitigation needed for Normal traffic."
                        st.rerun()

                # Render the persistent output
                if st.session_state.get('current_mitigation_output'):
                    st.markdown(st.session_state['current_mitigation_output'])

# TAB 2: Predictions Table (Fixed Mitigation Logic)
with tab2:
    st.subheader(" Detection History")
    
    if st.session_state.get('detections'):
        detections = st.session_state.detections
        
        # Filters
        col_filter1, col_filter2, col_filter3 = st.columns(3)
        
        with col_filter1:
            attack_filter = st.multiselect(
                "Filter by Attack Type",
                options=['DoS', 'Probe', 'R2L', 'U2R', 'Normal'],
                default=['DoS', 'Probe', 'R2L', 'U2R']
            )
        
        with col_filter2:
            severity_filter = st.multiselect(
                "Filter by Severity",
                options=['High', 'Medium', 'Low', 'Safe'],
                default=['High', 'Medium']
            )
        
        with col_filter3:
            limit = st.slider("Show last N records", 10, 500, 50)
        
        # Filter data
        filtered = [d for d in detections 
                   if d['attack_type'] in attack_filter 
                   and d['severity'] in severity_filter][-limit:]
        
        # Display table
        if filtered:
            df = pd.DataFrame(filtered)
            
            # Format for display (confidence removed)
            display_df = df[['timestamp', 'attack_type', 'severity']].copy()
            display_df['emoji'] = display_df['severity'].apply(get_severity_emoji)
            display_df = display_df[['emoji', 'timestamp', 'attack_type', 'severity']]
            display_df.columns = ['', 'Timestamp', 'Attack Type', 'Severity']
            st.dataframe(display_df, use_container_width=True, height=400)
            
            # Detailed view
            st.markdown("---")
            st.subheader(" Detailed Analysis")
            
            selected_idx = st.selectbox(
                "Select detection for detailed view",
                range(len(filtered)),
                format_func=lambda x: f"{filtered[x]['timestamp']} - {filtered[x]['attack_type']}"
            )
            
            if selected_idx is not None:
                selected = filtered[selected_idx]
                
                col_detail1, col_detail2 = st.columns([1, 1])
                
                with col_detail1:
                    st.markdown(f"""
                    **Detection Details:**
                    - **Attack Type**: {get_severity_emoji(selected['severity'])} {selected['attack_type']}
                    - **Severity**: {selected['severity']}
                    - **Timestamp**: {selected['timestamp']}
                    - **Prediction ID**: {selected.get('prediction_id', 'N/A')}
                    """)
                    
                    # Get description
                    description = st.session_state.inference_engine.get_attack_description(
                        selected['attack_type']
                    )
                    st.info(f"**About this attack:**\n{description}")
                
                with col_detail2:
                    st.markdown("** AI-Powered Mitigation Steps**")
                    
                    # FIX: Use session state to store and force display the mitigation output
                    if st.button("Generate Recommendations", key=f"gen_rec_{selected_idx}"):
                        if selected['attack_type'] != 'Normal':
                            with st.spinner(" Consulting security AI..."):
                                mitigation = st.session_state.llm_assistant.get_mitigation_steps(
                                    selected['attack_type']
                                )
                                # Store the output persistently
                                st.session_state['current_mitigation_output'] = mitigation
                                
                                # Log action
                                log_audit_event(
                                    action="Generated Mitigation",
                                    user=st.session_state.get('username', 'admin'),
                                    details=f"Attack: {selected['attack_type']}",
                                    severity="INFO"
                                )
                                # Rerun to force display
                                st.rerun()
                        else:
                            st.session_state['current_mitigation_output'] = "No mitigation needed for Normal traffic."
                            st.rerun()

                    # Render the persistent output outside the button click
                    if st.session_state['current_mitigation_output']:
                        st.markdown(st.session_state['current_mitigation_output'])


        else:
            st.info("No detections match the selected filters")
    else:
        st.info("No detections available. Upload and analyze traffic data first.")

# TAB 3: Test with Sample Data (Fixed Mitigation Logic)
with tab3:
    st.subheader(" Test Detection System")
    st.markdown("Generate synthetic network traffic for testing the detection system")
    
    col_test1, col_test2 = st.columns(2)
    
    with col_test1:
        # Default n_samples reduced for faster generation
        n_samples = st.number_input("Number of samples to generate", 10, 1000, 50) 
        # Default attack ratio increased to guarantee detection for demo
        attack_ratio = st.slider("Attack traffic ratio", 0.0, 1.0, 0.8, 0.05) 
    
    with col_test2:
        st.info(f"""
        **Test Configuration:**
        - Total Samples: {n_samples}
        - Expected Attacks: ~{int(n_samples * attack_ratio)}
        - Expected Normal: ~{int(n_samples * (1-attack_ratio))}
        """)
    
    # Analyze button setup
    if st.button(" Generate & Analyze Test Data", type="primary"):
        st.session_state['current_mitigation_output'] = "" # Clear previous mitigation output
        with st.spinner(" Generating synthetic traffic..."):
            # Generate data
            test_data = generate_synthetic_traffic(n_samples, attack_ratio)
            st.success(f"[OK] Generated {len(test_data)} synthetic network flows")
            
            # Show sample
            with st.expander(" Sample Data"):
                st.dataframe(test_data.head(10), use_container_width=True)
        
        with st.spinner(" Running detection analysis..."):
            # Analyze
            predictions = st.session_state.inference_engine.batch_predict(test_data)
            
            # Add to detections
            for pred in predictions:
                add_detection(pred)
            
            st.success(f"[OK] Analysis complete!")
            
            # Store latest predictions temporarily for display/selection
            st.session_state['latest_test_predictions'] = predictions 
            
            # Show results
            result_df = pd.DataFrame(predictions)
            
            # Rerun to display analysis output
            st.rerun() 


    # Section to display results AFTER clicking the button (requires st.session_state check)
    if 'latest_test_predictions' in st.session_state and st.session_state['latest_test_predictions']:
        latest_predictions = st.session_state['latest_test_predictions']
        result_df = pd.DataFrame(latest_predictions)
        
        # --- Start Display ---
        
        # Show table (confidence removed)
        display_df = result_df[['timestamp', 'attack_type', 'severity']].copy()
        display_df['emoji'] = display_df['severity'].apply(get_severity_emoji)
        display_df = display_df[['emoji', 'timestamp', 'attack_type', 'severity']]
        display_df.columns = ['', 'Timestamp', 'Attack Type', 'Severity']
        st.markdown("**Detection Results (Latest Batch):**")
        st.dataframe(display_df, use_container_width=True, height=200)

        # Detailed Analysis Section
        st.markdown("---")
        st.subheader(" Detailed Analysis of Latest Batch")

        # Map the predictions list to indices for the selectbox
        selected_idx = st.selectbox(
            "Select flow for detailed view and mitigation",
            range(len(latest_predictions)),
            format_func=lambda x: f"{latest_predictions[x]['timestamp']} - {latest_predictions[x]['attack_type']}",
            key='test_select_box' # Unique key
        )
        
        if selected_idx is not None:
            selected = latest_predictions[selected_idx]
            
            col_detail1, col_detail2 = st.columns([1, 1])

            with col_detail1:
                st.markdown(f"""
                **Detection Details:**
                - **Attack Type**: {get_severity_emoji(selected['severity'])} {selected['attack_type']}
                - **Severity**: {selected['severity']}
                - **Timestamp**: {selected['timestamp']}
                """)

                # Get description
                description = st.session_state.inference_engine.get_attack_description(
                    selected['attack_type']
                )
                st.info(f"**About this attack:**\n{description}")

            with col_detail2:
                st.markdown("** AI-Powered Mitigation Steps**")
                
                # FIX: Use key from session state for button and trigger state change
                if st.button("Generate Recommendations", key="gen_rec_test_tab_run"): 
                    if selected['attack_type'] != 'Normal':
                        with st.spinner(" Consulting security AI..."):
                            mitigation = st.session_state.llm_assistant.get_mitigation_steps(
                                selected['attack_type']
                            )
                            # Store result persistently
                            st.session_state['current_mitigation_output'] = mitigation
                            
                            # Log action
                            log_audit_event(
                                action="Generated Mitigation",
                                user=st.session_state.get('username', 'admin'),
                                details=f"Attack: {selected['attack_type']} (Test Tab)",
                                severity="INFO"
                            )
                            st.rerun()
                    else:
                        st.session_state['current_mitigation_output'] = "No mitigation needed for Normal traffic."
                        st.rerun()
                
                # Render the persistent output
                if st.session_state['current_mitigation_output']:
                    st.markdown(st.session_state['current_mitigation_output'])

        # Summary (Moved to the bottom)
        attack_summary = result_df['attack_type'].value_counts()
        severity_summary = result_df['severity'].value_counts()
        
        st.markdown("---")
        col_sum1, col_sum2 = st.columns(2)
        
        with col_sum1:
            st.markdown("**Attack Type Distribution:**")
            for attack, count in attack_summary.items():
                st.write(f"• {attack}: {count}")
        
        with col_sum2:
            st.markdown("**Severity Distribution:**")
            for severity, count in severity_summary.items():
                emoji = get_severity_emoji(severity)
                st.write(f"{emoji} {severity}: {count}")


# Footer
st.markdown("---")
st.caption(" NIDS Threat Console | Powered by Random Forest ML + Foundation-Sec LLM")
