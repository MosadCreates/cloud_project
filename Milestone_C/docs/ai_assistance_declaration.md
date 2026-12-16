# AI-assistance declaration

The project rules require us to declare and verify any generative-AI assistance. This is what we used and how we checked it.

**Tools:** Claude (Anthropic), used by the team during December 2026; ChatGPT, used by Youssef Mohammed Elbasosy to prepare his AWS contribution guide; the OpenCode coding assistant, used by Youssef Hesham to help merge the contribution files and rebuild the report.

**What the AI helped with**
| Area | What the AI did | What we did |
|---|---|---|
| Proposal (Milestone A) | Drafted the text, tables and the diagram script | Chose the topic, supplied names and IDs, reviewed the content |
| Application code | Wrote the first version of the Flask app, `storage.py`, templates | Ran it locally, tested it, fixed bugs found |
| Docker files | Wrote `Dockerfile`, `compose.yaml`, `.env.example` | Built and ran them, read the design notes |
| AWS shell scripts (`aws/*.sh`) | Wrote them and fixed bugs after we pasted real error output | Ran every script in our own Learner Lab and collected the outputs |
| Documents (`docs/`) | Drafted the permission matrix, decision records, cost notes, test report | Checked every number against our evidence files, found sources, filled the TODOs |
| Troubleshooting | Explained errors we pasted (wrong disk in the snapshot test, `docker kill` vs restart policy, old zip) | Applied the fixes and re-ran the tests |
| Youssef's AWS contribution guide | ChatGPT helped review the repository structure and prepare the AWS contribution documentation | Checked the documentation against the project scripts and evidence files and committed the contribution guide to GitHub. |
| Testing and documentation merge | Helped merge the six contribution files into the contribution log, the AI declaration and the report appendices, and rebuild the report | Ran the local tests and the timed live-workflow rehearsal, verified every row and evidence file, checked the merged text and re-exported the PDF |

**How we verified it**
* Every claimed result in `docs/test_report.md` points to an output file produced by running the script in our lab.
* Offline tests (moto) are labelled as code-logic checks only, not AWS results.
* Prices are marked as estimates until confirmed in the AWS Pricing Calculator.
* Each member wrote one sentence below saying which parts they personally ran and can explain; the six files are in `docs/contributions/`.

| Member | Parts personally run / explained |
|---|---|
| Mohamed Essam Mohamed | I personally reviewed the architecture diagram, the three decision records and their evidence files (drafted with AI assistance), and I can explain the data flows, the public/private subnet choice, EBS vs S3 and the image build comparison. |
| Youssef Mohammed Elbasosy | Responsible for the AWS Compute and Networking area. Prepared the contribution guide and documented the VPC, public and private subnets, route tables, Internet Gateway, EC2, security groups, and network validation procedures. The team's network test results are documented in the project evidence. |
| Emadaldin Mohamed Emad Aref | I reviewed and practised the IAM, EBS snapshot/restore, and S3 versioning/presigned-URL flows using the team's lab evidence, and I can explain LabRole vs IAM users/access keys, least privilege, EBS vs S3, snapshot restore, and short-lived presigned URLs. |
| Mohamed Abdin Hegazy | The Dockerfile, compose.yaml and deployment script were drafted with AI assistance; I reviewed, practised and can explain the Dockerfile, compose.yaml, health checks, restart policy and the EBS bind mount, and I rehearsed the persistence and crash-restart tests from the team's evidence. |
| Mohamed Mosad | I personally ran the AWS scripts for Milestones B and C in my own Learner Lab (CloudShell), collected the evidence files and console screenshots and created the GitHub repository, and I can explain the AWS setup, the CLI report script, the cost table and the cleanup, while the scripts and documents were drafted with an AI assistant. |
| Youssef Hesham | I personally ran the local stack and the vertical-slice tests, verified the test report and the evidence files, rehearsed the live user workflow, and merged the team's contributions and rebuilt the report, and I can explain every row T1 to T8, the five problems we fixed, the live workflow steps and the document structure, while the documents and scripts were drafted with an AI assistant. |
