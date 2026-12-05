# --- MULTI-TARGET VULNERABILITY SCANNER (ISOLATED FRAGMENT SO 3S REFRESH NEVER RESETS INPUTS) ---
@st.fragment
def security_scanner_section():
    st.subheader("🔐 Vulnerability & Security Scanner (HTTPS • CSV • PDF)")

    scan_col_url, scan_col_file = st.columns(2)

    with scan_col_url:
        with st.container(border=True):
            st.markdown("#### 🌐 HTTPS Endpoint Audit")
            audit_https_input = st.text_input(
                "Enter HTTPS URL",
                placeholder="https://example.com or https://expired.badssl.com",
                key="sec_https_input",
            )
            if st.button("🛡️ Scan HTTPS URL", use_container_width=True, type="primary", key="btn_scan_https"):
                target_url_val = (st.session_state.get("sec_https_input") or audit_https_input or "").strip()
                if target_url_val:
                    with st.spinner("Scanning TLS, OWASP headers, cookies & secrets..."):
                        st.session_state["last_sec_scan"] = security_scanner.scan_https_vulnerabilities(target_url_val)
                else:
                    st.warning("Enter an `https://` URL to scan.")

    with scan_col_file:
        with st.container(border=True):
            st.markdown("#### 📄 CSV & PDF Document Audit")
            uploaded_doc = st.file_uploader(
                "Upload CSV or PDF File",
                type=["csv", "pdf"],
                key="sec_file_uploader",
            )
            active_file = uploaded_doc or st.session_state.get("sec_file_uploader")
            if st.button("🔎 Scan Uploaded File", use_container_width=True, type="primary", key="btn_scan_file"):
                if active_file is not None:
                    raw_bytes = active_file.getvalue()
                    fname = active_file.name
                    with st.spinner(f"Auditing {fname} ({len(raw_bytes) / 1024:.1f} KB)..."):
                        if fname.lower().endswith(".csv"):
                            st.session_state["last_sec_scan"] = security_scanner.scan_csv_vulnerabilities(raw_bytes, fname)
                        else:
                            st.session_state["last_sec_scan"] = security_scanner.scan_pdf_vulnerabilities(raw_bytes, fname)
                else:
                    st.warning("Upload a `.csv` or `.pdf` file first.")

    if "last_sec_scan" in st.session_state:
        scan_res = st.session_state["last_sec_scan"]
        if not scan_res.get("ok"):
            st.error(f"🚫 {scan_res.get('error')}")
        else:
            rep = scan_res["report"]
            sev = rep.overall_severity.upper()
            sev_icon = "🔴" if sev in {"CRITICAL", "HIGH"} else ("🟡" if sev == "MEDIUM" else "🟢")

            with st.container(border=True):
                s_m1, s_m2, s_m3, s_m4 = st.columns(4)
                s_m1.metric("Target", scan_res["type"])
                s_m2.metric("Severity", f"{sev_icon} {sev}")
                s_m3.metric("Risk Score", f"{rep.risk_score} / 100")
                s_m4.metric("Findings", scan_res["findings_count"])

                st.caption(f"📡 {scan_res['telemetry']}")
                st.markdown(f"**Summary:** {rep.executive_summary}")
                st.markdown("**Findings:**")
                st.markdown(rep.findings_breakdown)
                st.markdown("**Remediation:**")
                st.markdown(rep.remediation_steps)

                if scan_res.get("extracted_urls"):
                    with st.expander(f"🔗 Extracted PDF URLs ({len(scan_res['extracted_urls'])})"):
                        for u in scan_res["extracted_urls"]:
                            st.code(u)

                act_c1, act_c2 = st.columns(2)
                with act_c1:
                    sec_md = f"""# Security Audit Report
- **Target:** `{scan_res['target']}` ({scan_res['type']})
- **Severity:** {sev} ({rep.risk_score}/100)
- **Telemetry:** {scan_res['telemetry']}

## Summary
{rep.executive_summary}

## Findings
{rep.findings_breakdown}

## Remediation
{rep.remediation_steps}
"""
                    st.download_button(
                        label="📥 Download Security Report (.md)",
                        data=sec_md,
                        file_name="sentinel_security_audit.md",
                        mime="text/markdown",
                        use_container_width=True,
                        key="dl_sec_audit_md",
                    )
                with act_c2:
                    if scan_res["findings_count"] > 0:
                        if st.button("🗄️ Save to Audit Trail", use_container_width=True, key="btn_save_sec_audit"):
                            db.log_incident(
                                {
                                    "service_name": f"Security Audit ({scan_res['type']})",
                                    "target_url": str(scan_res["target"])[:200],
                                    "error_summary": f"{sev} Exposure ({scan_res['findings_count']} findings, Risk {rep.risk_score}/100)",
                                    "root_cause": rep.executive_summary,
                                    "recommended_action": "APPLY_SECURITY_HARDENING",
                                    "confidence": 96,
                                    "cited_source": "enterprise_sre_security_audit.json",
                                    "mttr_seconds": 1.2,
                                    "healing_mode": "Security Audit",
                                    "post_mortem": f"{rep.findings_breakdown}\n\n**Remediation:**\n{rep.remediation_steps}",
                                }
                            )
                            st.toast("Saved to Supabase!", icon="🗄️")


security_scanner_section()