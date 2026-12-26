# Gemini Unverified Items

Every core analytical figure (M1–M4) passed direct execution and reconciliation. Only the following external / historical items cannot be verified solely from the local project repository:

| Item | Reason Unverified | Evidence Needed to Verify |
|---|---|---|
| Live Streamlit URL availability (`https://zippto-night-owl-j8kknfcjiipqcev2mjf8yd.streamlit.app/`) | URL recorded in `README.md`, not externally fetched during this local audit. | Open URL in a browser or confirm deployment health in Streamlit Cloud. |
| GitHub repository public status (`https://github.com/pradipta2005/zippto-night-owl`) | Referenced in draft report; no external network/GitHub API check was executed. | Confirm repository visibility and contents directly on GitHub. |
| Original M1–M4 AI authoring prompts & chat logs | Not retained inside the repository. | Personal records outside the repo (already noted transparently in `reports/ai_judgment_notes.md`). |
| Contractual SLA target for on-time delivery | No external SLA benchmark exists in `data/raw/`. | Company SLA contract or brief (do not label `80.31%` compliant/strong without it). |
| Root causes of elevated night-time refunds (`2.72%` vs `1.81%`) | Dataset contains refund values and status, but no reason codes (stockout, quality, fraud, delay). | Refund-reason table from operations. |
| Avoidable fixed store cost & demand spillover under consolidation | Accounting allocates `₹2,300/store-night` equally; does not measure lease/staff notice terms or customer spillover. | Controlled operational pilot in Hyderabad / Gurugram. |
