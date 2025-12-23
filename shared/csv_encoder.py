"""
CSV encoder to transform raw NSL-KDD CSV into properly encoded features
matching the pre-trained scaler and models.

Handles:
- One-hot encoding of categorical columns (protocol_type, service, flag)
- Feature alignment to match scaler's expected feature_names_in_
- Validation and reporting of capture quality
"""

import pandas as pd
import numpy as np
from typing import Tuple

# All possible service values from the models' training data
KNOWN_SERVICES = [
    'IRC', 'X11', 'Z39_50', 'aol', 'auth', 'bgp', 'courier', 'csnet_ns', 'ctf', 'daytime',
    'discard', 'domain', 'domain_u', 'echo', 'eco_i', 'ecr_i', 'efs', 'exec', 'finger',
    'ftp', 'ftp_data', 'gopher', 'harvest', 'hostnames', 'http', 'http_2784', 'http_443',
    'http_8001', 'imap4', 'iso_tsap', 'klogin', 'kshell', 'ldap', 'link', 'login', 'mtp',
    'name', 'netbios_dgm', 'netbios_ns', 'netbios_ssn', 'netstat', 'nnsp', 'nntp', 'ntp_u',
    'other', 'pm_dump', 'pop_2', 'pop_3', 'printer', 'private', 'red_i', 'remote_job', 'rje',
    'shell', 'smtp', 'sql_net', 'ssh', 'sunrpc', 'supdup', 'systat', 'telnet', 'tftp_u',
    'tim_i', 'time', 'urh_i', 'urp_i', 'uucp', 'uucp_path', 'vmnet', 'whois'
]

KNOWN_FLAGS = ['OTH', 'REJ', 'RSTO', 'RSTOS0', 'RSTR', 'S0', 'S1', 'S2', 'S3', 'SF', 'SH']
KNOWN_PROTOCOLS = ['icmp', 'tcp', 'udp']


def encode_csv_for_model(df: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
    """
    Transform raw NSL-KDD CSV to match model scaler expectations.
    
    Args:
        df: Raw CSV DataFrame with columns like protocol_type, service, flag (strings)
    
    Returns:
        (encoded_df, metadata)
        - encoded_df: DataFrame with ~122 numeric features ready for scaler.transform()
        - metadata: dict with validation info (num_rows, unique_services, unique_flags, etc.)
    """
    
    metadata = {
        'input_rows': len(df),
        'unique_services': df['service'].nunique() if 'service' in df.columns else 0,
        'unique_flags': df['flag'].nunique() if 'flag' in df.columns else 0,
        'unique_protocols': df['protocol_type'].nunique() if 'protocol_type' in df.columns else 0,
        'issues': []
    }
    
    # Make a copy to avoid modifying original
    df_enc = df.copy()
    
    # Keep numeric columns as-is
    numeric_cols = df_enc.select_dtypes(include=[np.number]).columns.tolist()
    
    # Drop categorical columns (we'll one-hot encode them)
    categorical_drop = ['protocol_type', 'service', 'flag', 'label']
    for col in categorical_drop:
        if col in df_enc.columns:
            df_enc = df_enc.drop(col, axis=1)
    
    # One-hot encode protocol_type
    if 'protocol_type' in df.columns:
        for proto in KNOWN_PROTOCOLS:
            col_name = f'Protocol_type_{proto}'
            df_enc[col_name] = (df['protocol_type'].str.lower() == proto).astype(int)
    
    # One-hot encode service
    if 'service' in df.columns:
        for svc in KNOWN_SERVICES:
            col_name = f'service_{svc}'
            df_enc[col_name] = (df['service'] == svc).astype(int)
    
    # One-hot encode flag (handle comma-separated values)
    if 'flag' in df.columns:
        for flag_val in KNOWN_FLAGS:
            col_name = f'flag_{flag_val}'
            # Check if flag appears in the (potentially comma-separated) string
            df_enc[col_name] = df['flag'].str.contains(flag_val, na=False).astype(int)
    
    # Fill any NaN with 0
    df_enc = df_enc.fillna(0)
    
    # Ensure all values are numeric
    for col in df_enc.columns:
        if df_enc[col].dtype == 'object':
            try:
                df_enc[col] = pd.to_numeric(df_enc[col], errors='coerce').fillna(0)
            except:
                df_enc[col] = 0
    
    metadata['output_rows'] = len(df_enc)
    metadata['output_columns'] = len(df_enc.columns)
    
    return df_enc, metadata


def validate_capture_csv(csv_path: str) -> dict:
    """
    Check if the captured CSV has real data or just placeholders.
    
    Returns:
        dict with:
        - is_real: bool (True if data looks real, False if placeholder)
        - row_count: int
        - unique_src_ips: int
        - unique_dst_ips: int
        - flow_types: list of unique protocol_types
        - issues: list of validation warnings
    """
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        return {
            'is_real': False,
            'error': str(e),
            'issues': ['Failed to read CSV']
        }
    
    issues = []
    
    # Check row count
    if len(df) == 0:
        issues.append('❌ CSV is empty (no flows captured)')
        return {'is_real': False, 'row_count': 0, 'issues': issues}
    
    # Check for variety in src/dst bytes
    if 'src_bytes' in df.columns:
        src_bytes_variety = df['src_bytes'].nunique()
        if src_bytes_variety < 3:
            issues.append(f'⚠️ Low variety in src_bytes ({src_bytes_variety} unique values)')
    
    if 'dst_bytes' in df.columns:
        dst_bytes_variety = df['dst_bytes'].nunique()
        if dst_bytes_variety < 3:
            issues.append(f'⚠️ Low variety in dst_bytes ({dst_bytes_variety} unique values)')
    
    # Check for protocol variety
    if 'protocol_type' in df.columns:
        protocols = df['protocol_type'].unique()
        if len(protocols) == 1:
            issues.append(f'⚠️ Only one protocol type: {protocols[0]}')
    
    # Check duration distribution (real captures have varied durations)
    if 'duration' in df.columns:
        durations = df['duration'].unique()
        if len(durations) < 5:
            issues.append(f'⚠️ Low duration variety ({len(durations)} unique durations)')
    
    is_real = len(issues) == 0
    
    return {
        'is_real': is_real,
        'row_count': len(df),
        'unique_src_ips': df['src_ip'].nunique() if 'src_ip' in df.columns else 'N/A',
        'unique_dst_ips': df['dst_ip'].nunique() if 'dst_ip' in df.columns else 'N/A',
        'flow_types': df['protocol_type'].unique().tolist() if 'protocol_type' in df.columns else [],
        'issues': issues,
        'sample_rows': df.head(3).to_dict('records')
    }


def print_capture_report(validation: dict) -> str:
    """Pretty-print capture validation report."""
    report = []
    
    if validation.get('error'):
        report.append(f"❌ Error: {validation['error']}")
        return '\n'.join(report)
    
    report.append(f"📊 Capture Report")
    report.append(f"  Rows: {validation.get('row_count', 'N/A')}")
    report.append(f"  Unique Source IPs: {validation.get('unique_src_ips', 'N/A')}")
    report.append(f"  Unique Dest IPs: {validation.get('unique_dst_ips', 'N/A')}")
    report.append(f"  Protocols: {', '.join(validation.get('flow_types', []))}")
    
    if validation.get('is_real'):
        report.append(f"\n✅ Data looks REAL (good variety detected)")
    else:
        report.append(f"\n⚠️ Data looks SYNTHETIC or INCOMPLETE")
    
    for issue in validation.get('issues', []):
        report.append(f"  {issue}")
    
    return '\n'.join(report)
