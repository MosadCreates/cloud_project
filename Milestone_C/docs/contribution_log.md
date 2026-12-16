# Individual contribution log

The project file requires each member to keep a log with: member, task, date, and a commit or evidence reference.
**Each member filled in their own rows, truthfully**, in `docs/contributions/<name>.md`; the rows below are merged from those six files and the same table is in Appendix A of the report.
Use Git commits once the repository is on GitHub (`git log --author`).

| Member | Task | Date | Commit / evidence |
|---|---|---|---|
| Mohamed Essam Mohamed (21100810) | Reviewed the architecture diagram and its six data flows against the deployment evidence | 2026-12-14 | `report/architecture_diagram.png`; `evidence/aws_vpc_ec2.txt`; `evidence/network_tests.txt` |
| Mohamed Essam Mohamed (21100810) | Reviewed the three design decision records and checked their measured numbers against the evidence files | 2026-12-14 | `docs/decisions/`; `evidence/docker_image_comparison.txt`; `evidence/ebs_snapshot_restore.txt`; `evidence/aws_cli_operations.txt` |
| Mohamed Essam Mohamed (21100810) | Integration review: compared the proposal with the built system (HTTPS on 443 not implemented) and checked the recovery risk of the database password stored in `.env` on the root disk | 2026-12-14 | `compose.yaml`; `aws/05_deploy_app.sh` |
| Youssef Mohammed Elbasosy (23101518) | Prepared the AWS Compute and Networking contribution guide, documenting the VPC, public and private subnets, route tables, Internet Gateway, EC2 instance and security group configuration | 2026-12-15 | `docs/contributions/youssef_mohammed_elbasosy.md` |
| Youssef Mohammed Elbasosy (23101518) | Documented the network validation procedures, including HTTP access, application-to-database connectivity, PostgreSQL exposure and SSH access restrictions | 2026-12-15 | `aws/09_network_tests.sh`; `evidence/network_tests.txt` |
| Youssef Mohammed Elbasosy (23101518) | Updated his individual contribution record and AI-assistance declaration | 2026-12-15 | `docs/contribution_log.md`; `docs/ai_assistance_declaration.md` |
| Emadaldin Mohamed Emad Aref (23101425) | Reviewed the IAM permission matrix for LabRole, the lab user, and the deployed app (drafted for the team), and can explain the least-privilege choices | 2026-12-14 | `docs/iam_permission_matrix.md`; `evidence/iam_tests.txt`; `evidence/labrole_policy_denied.txt` |
| Emadaldin Mohamed Emad Aref (23101425) | Reviewed and practised the `aws/08_iam_tests.sh` flow: EC2 identity as `assumed-role/LabRole`, no access keys on the server, S3 list/put/get allowed, `iam:CreateUser` denied | 2026-12-14 | `aws/08_iam_tests.sh`; `evidence/iam_tests.txt` |
| Emadaldin Mohamed Emad Aref (23101425) | Reviewed the EBS snapshot and restore flow: snapshot `snap-0455300efccbaf4dd` restored to a new volume, marker file and PostgreSQL files confirmed in the evidence, restored volume deleted afterwards | 2026-12-14 | `aws/06_snapshot_restore.sh`; `evidence/ebs_snapshot_restore.txt` |
| Emadaldin Mohamed Emad Aref (23101425) | Reviewed the S3 protection and sharing setup: versioning Enabled, Block Public Access On, two versions of `reports/low-stock.csv`, and 300 s presigned URLs from the app | 2026-12-14 | `app/storage.py`; `evidence/aws_cli_operations.txt`; `evidence/offline_s3_logic_test.txt`; `evidence/screenshots/R5_s3_versioning.png`; `evidence/screenshots/R5_s3_versions.png`; `evidence/screenshots/R5_s3_block_public_access.png` |
| Emadaldin Mohamed Emad Aref (23101425) | Reviewed the live console evidence for EC2 Volumes, EC2 Snapshots, and S3 `reports/` (with Show versions on) and can explain where each item is shown | 2026-12-14 | `evidence/screenshots/R4_ebs_volume.png`; `evidence/screenshots/R4_ebs_snapshot.png`; `evidence/screenshots/R5_s3_versions.png` |
| Mohamed Abdin Hegazy (23101465) | Reviewed, practised and can explain the multi-stage Dockerfile (slim base, non-root user, HEALTHCHECK), drafted with AI assistance | 2026-12-14 | `Dockerfile`; `evidence/docker_image_comparison.txt` (1630 / 254 / 258 MiB) |
| Mohamed Abdin Hegazy (23101465) | Reviewed, practised and can explain `compose.yaml`: app + db services, `depends_on` `service_healthy`, `restart: unless-stopped`, database port not published, `DB_DATA_PATH` switch to the EBS bind mount; drafted with AI assistance | 2026-12-14 | `compose.yaml`; `.env.example`; `.dockerignore` |
| Mohamed Abdin Hegazy (23101465) | Reviewed, practised and can explain the deployment script `aws/05_deploy_app.sh`: builds and starts the stack on EC2, creates `.env` on the server with random secrets; drafted with AI assistance | 2026-12-14 | `aws/05_deploy_app.sh` |
| Mohamed Abdin Hegazy (23101465) | Reviewed and rehearsed the persistence and failure test `aws/10_persistence_and_failure.sh` from the team's evidence (data survives container recreation, 7 items before and after); the cited evidence came from the team's lab runs | 2026-12-14 | `evidence/persistence_and_failure.txt` |
| Mohamed Abdin Hegazy (23101465) | Reviewed and rehearsed the crash-restart test `aws/11_crash_restart.sh` from the team's evidence (`kill -9` on the host PID, container returns healthy, RestartCount 0 to 1); the cited evidence came from the team's lab runs | 2026-12-14 | `aws/11_crash_restart.sh` |
| Mohamed Mosad (23101471) | Milestone B: created the VPC, subnets, security group and EC2 instance in his Learner Lab with `aws/01_network_and_ec2.sh`, listed them with `aws/02_describe_evidence.sh`, took the CloudShell screenshots, and removed everything afterwards with `aws/99_cleanup.sh` | 2026-12-14 | `Milestone_B/evidence/aws_vpc_ec2.txt`; `Milestone_B/evidence/screenshots/B_cloudshell_1_network_and_ec2_run.png`, `B_cloudshell_2_subnets_and_route_tables.png`, `B_cloudshell_3_security_group_and_instance.png` |
| Mohamed Mosad (23101471) | Milestone C: built and deployed the final environment in his Learner Lab with `aws/01_network_and_ec2.sh`, `aws/03_ebs_s3_setup.sh` and `aws/05_deploy_app.sh`; re-ran `05_deploy_app.sh` after finding that an old zip had been deployed | 2026-12-14 | `evidence/aws_vpc_ec2.txt` |
| Mohamed Mosad (23101471) | Ran the test scripts in CloudShell and saved their output: `07_cli_operations.sh`, `08_iam_tests.sh`, `09_network_tests.sh`, `06_snapshot_restore.sh` (resumed after the first attempt mounted the wrong disk), `10_persistence_and_failure.sh`, `11_crash_restart.sh`, `12_stop_start_test.sh`. Reported each script error so it could be fixed. | 2026-12-14 | `evidence/aws_cli_operations.txt`, `iam_tests.txt`, `network_tests.txt`, `ebs_snapshot_restore.txt`, `persistence_and_failure.txt`, `crash_restart.txt`, `ec2_stop_start.txt` |
| Mohamed Mosad (23101471) | Used the deployed application on EC2 (added items with photos, exported the report twice to create two S3 versions) and took the application and console screenshots (EC2, security group, VPC, subnets, route tables, EBS volume and snapshot, S3 versions, versioning, Block Public Access, lab credit) | 2026-12-14 | `evidence/screenshots/` (T1, T4 and R1 to R8 files) |
| Mohamed Mosad (23101471) | Created the GitHub repository and published the project to it | 2026-12-14 | commit `53edcd5` |
| Youssef Hesham (23101520) | Started the local Compose stack and ran `python tests/vertical_slice.py`: read every output line and confirmed 13 of 13 checks passed | 2026-12-16 | `evidence/local_vertical_slice_test_rerun_2026-12-16.txt` |
| Youssef Hesham (23101520) | Checked `docs/test_report.md` row by row (T1 to T8) against the evidence files, confirmed the five problems we fixed are described correctly, and kept the test report, README and report consistent | 2026-12-16 | `docs/test_report.md` |
| Youssef Hesham (23101520) | Prepared a small synthetic demo photo (under 3 MB) and rehearsed the live user workflow twice with a timer: staff1 logs in, adds an item with a photo, opens the photo, changes the quantity, exports the low-stock CSV, then manager1 sees no Add item and can still download the report | 2026-12-16 | `docs/demo_checklist.md`; `evidence/live_workflow_rehearsal_2026-12-16.txt` |
| Youssef Hesham (23101520) | Merged the six individual contribution files into `docs/contribution_log.md` (report Appendix A) and `docs/ai_assistance_declaration.md` (report Appendix C) | 2026-12-16 | `docs/contributions/` |
| Youssef Hesham (23101520) | Filled the cover (team number and section), rebuilt the technical report and re-exported it as PDF | 2026-12-16 | `report/Technical_Report.docx`; `report/Technical_Report.pdf` |

## Lead areas (from the proposal)
| # | Member | Lead area |
|---|---|---|
| 1 | Mohamed Essam Mohamed (21100810) | Solution architect / researcher |
| 2 | Youssef Mohammed Elbasosy (23101518) | AWS compute and networking |
| 3 | Emadaldin Mohamed Emad Aref (23101425) | Identity and storage |
| 4 | Mohamed Abdin Hegazy (23101465) | Docker and deployment |
| 5 | Mohamed Mosad (23101471) | Automation and cost |
| 6 | Youssef Hesham (23101520) | Testing and documentation |

Every member should be able to explain every part during the oral defense, not only their own area.
