# CSE363 - Canvas text submission (copy-ready)

**Team number / section:** Team 16 / Section: ________ (fill in your CSE363 section before pasting)

**Repository (Milestone C):** https://github.com/MosadCreates/cloud_project/tree/main/Milestone_C

**Project:** Inventory Manager for a Small Department Store Room - a containerized Flask + PostgreSQL
application on one AWS EC2 instance (t3.micro, Amazon Linux 2023) inside a custom VPC, with the
database on a separate EBS volume, photos and the low-stock CSV report in a private, versioned S3
bucket shared through 300-second presigned URLs, an instance role (LabRole) instead of access keys,
and everything created, tested and removed with AWS CLI scripts. All data is synthetic.

**Team members (Team 16):**
1. Mohamed Essam Mohamed (21100810) - Solution architect / researcher
2. Youssef Mohammed Elbasosy (23101518) - AWS compute and networking
3. Emadaldin Mohamed Emad Aref (23101425) - Identity and storage
4. Mohamed Abdin Hegazy (23101465) - Docker and deployment
5. Mohamed Mosad (23101471) - Automation and cost
6. Youssef Hesham (23101520) - Testing and documentation

**Submitted files in `Milestone_C/`:**
- `report/Technical_Report.docx` and `report/Technical_Report.pdf` (also `report/CSE363_Technical_Report.docx` / `.pdf`)
- `docs/` (test report T1 to T8, contribution log, AI-assistance declaration, IAM matrix, decision records, cost estimate)
- `evidence/` (outputs of every test and console screenshots)
- `app/`, `Dockerfile`, `compose.yaml`, `aws/` (scripts), `tests/` (test scripts), `README.md`

**Tests:** `python tests\vertical_slice.py` -> 13 of 13 checks passed. AWS tests T1 to T8 all passed
in the AWS Academy Learner Lab on 2026-12-14; the full table and the five problems we fixed are in
`docs/test_report.md`.
