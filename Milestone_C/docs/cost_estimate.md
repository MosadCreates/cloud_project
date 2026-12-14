# Cost estimate and cleanup (R8)

Region **us-east-1**, on-demand prices, USD. **All figures are estimates**, not measured bills: the Learner Lab hides the
Billing and Cost Explorer pages. Prices come from the AWS pricing pages (EC2 https://aws.amazon.com/ec2/pricing/on-demand/,
EBS https://aws.amazon.com/ebs/pricing/, S3 https://aws.amazon.com/s3/pricing/) and **must be re-checked in the AWS Pricing Calculator
https://calculator.aws/ before submission** (add the saved calculator link here: `TODO`).

## Assumptions
* About 60 hours of EC2 runtime in total over the project (several lab sessions of up to 4 hours).
* One t3.micro instance, one 8 GB root volume and one 8 GB data volume (both gp3).
* S3: under 1 GB of photos and reports; a few thousand requests.
* Snapshots: a few, each small because snapshots are incremental and our data is small.
* Small demo traffic, far below the free data-transfer allowance.

## Table
| Item | Quantity | Estimated cost |
|---|---|---|
| EC2 t3.micro | 60 h x about $0.0104/h | $0.62 |
| Root EBS gp3 | 8 GB x about $0.08/GB-month, about 1 month | $0.64 |
| Data EBS gp3 | 8 GB, about 1 month | $0.64 |
| EBS snapshots | about 2 GB stored x about $0.05/GB-month | $0.10 to $0.20 |
| S3 storage and requests | under 1 GB | under $0.05 |
| Public IPv4 address | 60 h x about $0.005/h | $0.30 |
| Data transfer out | small | about $0 |
| **Total** | | **about $2.5** |

## Possible hidden charges
| Risk | Why it costs | How we avoid it |
|---|---|---|
| Public IPv4 address | Billed per hour while the instance runs | Stop or terminate the instance when not working |
| EBS volumes of a **stopped** instance | EBS is billed while the volume exists, also when the instance is stopped | Delete volumes at the end |
| Snapshots | Billed per GB-month until deleted | `99_cleanup.sh` deletes all tagged snapshots |
| S3 object versions | Every overwrite of `reports/low-stock.csv` keeps a billed version | `99_cleanup.sh` empties all versions and delete markers before deleting the bucket |
| Elastic IP (idle) | Billed when not attached | We do not use one (needs instructor approval) |
| NAT Gateway | Hourly plus per-GB charge | Not used |
| Forgotten restored volumes | A restored volume bills until deleted | `06_snapshot_restore.sh` deletes it at the end (we saw `restored volume deleted`) |

## Cleanup checklist (run only when everything is collected)
- [ ] Download all of `evidence/` and take the final screenshots first.
- [ ] In CloudShell: `cd ~/Milestone_C/aws && bash 99_cleanup.sh`
- [ ] The script prints empty lines for "nothing left" (instances, volumes, snapshots) and an error saying the bucket no longer exists.
- [ ] Check in the console that these are empty or gone: EC2 > Instances, EC2 > Volumes, EC2 > Snapshots, S3 > buckets (our `inventory-mgr-...`), VPC > Your VPCs (`inventory-mgr-vpc`), Elastic IPs, Key pairs.
- [ ] Look at the credit shown in the Learner Lab dashboard and write the final value here. Value seen on 2026-12-14 after all tests: **Used $0 of $50** (`evidence/screenshots/R8_lab_credit.png`). Final value: `TODO`.
- [ ] Record the date and who ran the cleanup: `TODO`.

Status: the script was **tested in Milestone B for the network part**. The version with volumes, snapshots and the versioned bucket has **not been run yet**; it will be run at the end and the result written above.

