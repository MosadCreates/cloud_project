# Emadaldin Mohamed Emad Aref (23101425) - Identity and storage

## Contribution log

| Task | Date | Commit / evidence |
|---|---|---|
| Built and verified the IAM permission matrix for LabRole, lab user and the deployed app | 2026-12-14 | `docs/iam_permission_matrix.md`; `evidence/iam_tests.txt`; `evidence/labrole_policy_denied.txt` |
| Ran `aws/08_iam_tests.sh` from the EC2 instance: identity is `assumed-role/LabRole`, no access keys on the server, S3 list/put/get allowed, `iam:CreateUser` denied | 2026-12-14 | `aws/08_iam_tests.sh`; `evidence/iam_tests.txt` |
| Verified the EBS snapshot and restore: snapshot `snap-0455300efccbaf4dd` restored to a new volume, marker file and PostgreSQL files found, restored volume deleted afterwards | 2026-12-14 | `aws/06_snapshot_restore.sh`; `evidence/ebs_snapshot_restore.txt` |
| Checked S3 protection and sharing: versioning Enabled, Block Public Access On, two versions of `reports/low-stock.csv`, and 300 s presigned URLs from the app | 2026-12-14 | `app/storage.py`; `evidence/aws_cli_operations.txt`; `evidence/offline_s3_logic_test.txt`; `evidence/screenshots/R5_s3_versioning.png`; `evidence/screenshots/R5_s3_versions.png`; `evidence/screenshots/R5_s3_block_public_access.png` |
| Prepared the live console evidence for EC2 Volumes, EC2 Snapshots and S3 `reports/` with Show versions on | 2026-12-14 | `evidence/screenshots/R4_ebs_volume.png`; `evidence/screenshots/R4_ebs_snapshot.png`; `evidence/screenshots/R5_s3_versions.png` |

## AI-assistance statement (one sentence)

I personally ran `aws/08_iam_tests.sh` and verified the EBS restore and S3 versioning/presigned-URL flow, and I can explain LabRole vs IAM users/access keys, least privilege, EBS vs S3, snapshot restore and short-lived presigned URLs.
