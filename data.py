"""Shared dummy data generators."""

from __future__ import annotations

from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st

CLOUDS = ["AWS", "GCP", "Azure"]
REGIONS = ["us-east-1", "us-west-2", "eu-west-1"]
DEPLOYMENTS = ["Production", "Staging", "Development"]
LOOKBACK_DAYS = 540  # ~18 months


@st.cache_data
def get_compute_data() -> pd.DataFrame:
    np.random.seed(0)
    dates = pd.date_range(end=datetime.now(), periods=LOOKBACK_DAYS, freq="D")
    subcategories = {
        "Warehouse Compute": ("Core Compute", 3.0, (10, 24)),
        "Database Compute": ("Core Compute", 2.5, (8, 20)),
        "Kubernetes Compute": ("Core Compute", 2.0, (6, 18)),
        "Container Instances": ("Core Compute", 1.5, (4, 16)),
        "ML/AI Compute": ("Advanced Compute", 4.0, (5, 15)),
        "Data Processing": ("Advanced Compute", 2.2, (4, 14)),
        "API Calls": ("API & Microservices", 0.3, (1, 5)),
        "Serverless Functions": ("API & Microservices", 0.8, (1, 8)),
        "Queue Processing": ("API & Microservices", 0.7, (1, 6)),
    }
    rows = []
    for date in dates:
        seasonal = 1 + 0.1 * np.sin(date.dayofyear / 365 * 2 * np.pi)
        for subcat, (category, mult, (h_lo, h_hi)) in subcategories.items():
            for cloud in CLOUDS:
                for region in REGIONS:
                    hours = np.random.uniform(h_lo, h_hi)
                    cost = 100 * mult * np.random.uniform(0.8, 1.2) * seasonal
                    rows.append({
                        "date": date,
                        "subcategory": subcat,
                        "category": category,
                        "cloud": cloud,
                        "region": region,
                        "deployment": np.random.choice(DEPLOYMENTS),
                        "cost": cost,
                        "hours": hours,
                        "cph": cost / hours,
                    })
    return pd.DataFrame(rows)


@st.cache_data
def get_storage_data() -> pd.DataFrame:
    np.random.seed(1)
    dates = pd.date_range(end=datetime.now(), periods=LOOKBACK_DAYS, freq="D")
    subcategories = {
        "Logs": ("Standard", 1.0),
        "Operational Data": ("Standard", 2.0),
        "Early Retrieval": ("Infrequent Access", 0.5),
        "Early Deletion": ("Infrequent Access", 0.4),
        "Hybrid Tables": ("Intelligent Tiering", 1.8),
        "AI/ML Storage": ("Intelligent Tiering", 2.5),
        "Temp": ("Archive", 0.2),
        "Stage": ("Archive", 0.3),
        "Replication": ("Archive", 0.6),
    }
    rows = []
    for date in dates:
        seasonal = 1 + 0.08 * np.sin(date.dayofyear / 365 * 2 * np.pi)
        for subcat, (category, mult) in subcategories.items():
            for cloud in CLOUDS:
                for region in REGIONS:
                    tb = np.random.uniform(5, 80) * mult
                    cost = tb * np.random.uniform(14, 18) * seasonal
                    rows.append({
                        "date": date,
                        "subcategory": subcat,
                        "category": category,
                        "cloud": cloud,
                        "region": region,
                        "deployment": np.random.choice(DEPLOYMENTS),
                        "cost": cost,
                        "tb": tb,
                        "cpt": cost / tb,
                    })
    return pd.DataFrame(rows)


@st.cache_data
def get_network_data() -> pd.DataFrame:
    np.random.seed(2)
    dates = pd.date_range(end=datetime.now(), periods=LOOKBACK_DAYS, freq="D")
    subcategories = {
        "Data Egress": ("External Traffic", 2.0),
        "CDN": ("External Traffic", 1.2),
        "VPC": ("Infrastructure", 0.8),
        "Load Balancer": ("Infrastructure", 0.6),
        "DB Replication": ("Replication", 1.5),
        "Storage Replication": ("Replication", 1.0),
        "APIs": ("Data Services", 0.9),
        "Ingestion": ("Data Services", 1.1),
    }
    rows = []
    for date in dates:
        seasonal = 1 + 0.12 * np.sin(date.dayofyear / 365 * 2 * np.pi)
        for subcat, (category, mult) in subcategories.items():
            for cloud in CLOUDS:
                for region in REGIONS:
                    tb_xfer = np.random.uniform(10, 120) * mult
                    cost = tb_xfer * np.random.uniform(7, 10) * seasonal
                    rows.append({
                        "date": date,
                        "subcategory": subcat,
                        "category": category,
                        "cloud": cloud,
                        "region": region,
                        "deployment": np.random.choice(DEPLOYMENTS),
                        "cost": cost,
                        "tb_transferred": tb_xfer,
                        "cptt": cost / tb_xfer,
                    })
    return pd.DataFrame(rows)
