# CSE363 Cloud Computing Project - Inventory Manager on AWS

A small web application for a department store room (items with quantity, location and photo, low-stock report),
containerized with Docker Compose and deployed on AWS (EC2, VPC, IAM role, EBS, S3) in the AWS Academy Learner Lab.

**The final submission is in [`Milestone_C/`](Milestone_C/)**. Start with its README.

| Folder | What it is |
|---|---|
| [`Milestone_A/`](Milestone_A/) | Proposal (PDF and Word) and the scripts that build it |
| [`Milestone_B/`](Milestone_B/) | Technical checkpoint: local multi-container system, first AWS scripts, risks list |
| [`Milestone_C/`](Milestone_C/) | Final package: app, Dockerfile, `compose.yaml`, `.env.example`, AWS scripts, tests, evidence, docs, technical report |

Inside `Milestone_C/`:

| Path | Content |
|---|---|
| `app/`, `Dockerfile`, `compose.yaml`, `.dockerignore`, `.env.example` | Application and container setup |
| `aws/` | Numbered scripts that create, test and remove the AWS environment |
| `tests/` | Local application test and offline S3 logic test |
| `docs/` | IAM permission matrix, three decision records, cost and cleanup, test report, contribution log, AI-assistance declaration |
| `evidence/` | Output of every test and the console screenshots |
| `report/` | Technical report (Word and PDF) and the architecture diagram |

## Team
| Member | ID | Lead area |
|---|---|---|
| Mohamed Essam Mohamed | 21100810 | Solution architect / researcher |
| Youssef Mohammed Elbasosy | 23101518 | AWS compute and networking |
| Emadaldin Mohamed Emad Aref | 23101425 | Identity and storage |
| Mohamed Abdin Hegazy | 23101465 | Docker and deployment |
| Mohamed Mosad | 23101471 | Automation and cost |
| Youssef Hesham | 23101520 | Testing and documentation |

No credentials are stored in this repository. `.env`, key files and local state are excluded by `.gitignore`; all data is synthetic.
