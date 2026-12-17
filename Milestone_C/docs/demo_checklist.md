# Live demonstration checklist - Youssef Hesham (testing and documentation)

Purpose: run the user workflow live on EC2 in **2.5 minutes or less**, twice, and answer
questions about the tests (T1 to T8) and the five problems we fixed.

## 1. Before the slot (5 minutes)

| # | Do this | Check |
|---|---|---|
| 1 | Ask Elbasosy for the **current public IP** of `inventory-mgr-ec2` (it changes after every stop/start) | `curl http://<IP>/health` returns `{"status":"ok"}` |
| 2 | Confirm the demo photo is on the desktop: a `.jpg`/`.png` **under 3 MB** (synthetic only) | file size shown in Explorer is below 3,000 KB |
| 3 | Warm the demo: log in as `staff1` and add **one** test item with the photo | item page opens and shows the photo |
| 4 | Keep the passwords in a private note. **Never show `aws/app_logins.txt` or the passwords on screen** | - |
| 5 | Open a second tab on the login page so the demo starts clean | - |
| 6 | If EC2 is down: start the instance, wait for 3/3 checks, run `bash aws/05_deploy_app.sh` in CloudShell. If it still fails, fall back to the local stack (`http://localhost:8080`) and the screenshots | - |

## 2. The live workflow (target 2:00, hard limit 2:30)

| Step | What I do | What I say | Time |
|---|---|---|---|
| 1 | Open `http://<EC2 IP>` (http, not https) and log in as `staff1` | "This is the Inventory Manager running on the EC2 instance." | 0:20 |
| 2 | **Add item**: name, category, quantity, minimum, location, upload the photo, **Save** | "The Flask app saved the record in PostgreSQL and the photo in S3." | 0:40 |
| 3 | Open the photo in a new tab; point at `https://inventory-mgr-...s3...` and `X-Amz-Expires=300` | "This is a presigned S3 link: the bucket is private, and the link expires after 300 seconds." | 0:30 |
| 4 | Change the quantity (**Apply**), then **Low-stock report (CSV)** and open the file | "The report is stored in S3 (a new version each time) and downloaded through a presigned link." | 0:40 |
| 5 | Log out, log in as `manager1`: no **Add item** link; the report still works | "Staff and manager roles are enforced on the server, not only hidden in the page." | 0:20 |

Total: **2:30** maximum. Practise twice with a timer.

## 2b. Automated rehearsal against the real EC2 endpoint

From CloudShell (passwords stay in CloudShell; the script never prints them):

```bash
cd ~/cloud_project && git pull
cd Milestone_C
export STAFF_PASSWORD="$(grep '^staff1 password=' aws/app_logins.txt | cut -d= -f2)"
export MANAGER_PASSWORD="$(grep '^manager1 password=' aws/app_logins.txt | cut -d= -f2)"
python3 tests/live_workflow_rehearsal.py http://<EC2 IP> 2
```

Expected: two runs, `7/7 steps passed` each, each well under 150 seconds. This exercises the same five
steps as the browser demo (login, add item with photo, open photo, change quantity, CSV, manager role)
and leaves a few synthetic demo items in the database.

## 3. The one-line results to quote

* `python tests\vertical_slice.py` -> **13 of 13 checks passed** (local stack).
* `curl http://<EC2 IP>/health` -> `{"status":"ok"}` (HTTP 200).
* Low-stock CSV is stored at `reports/low-stock.csv`; each export adds an S3 **version**.
* Photo and report links are **presigned** and expire after **300 s**.

## 4. Questions I must be able to answer

**T1 to T8 (docs/test_report.md)**
| ID | One-sentence answer |
|---|---|
| T1 | Live user workflow on the EC2 endpoint: staff adds an item with a photo, exports the report; manager cannot add. |
| T2 | Both Compose services are `healthy`; the app reaches the database at `db:5432` over the Compose network; logs are visible. |
| T3 | 7 items before and after `compose down`/`up` and after an EC2 stop/start; `/data` is remounted from EBS. |
| T4 | Two versions of `reports/low-stock.csv`, versioning Enabled, all Block Public Access settings on, 300 s presigned URL. |
| T5 | Snapshot `snap-0455300efccbaf4dd` restored to a new volume; marker file and PostgreSQL files found; volume deleted. |
| T6 | 2 allowed paths (HTTP health, app to db) and 3 blocked paths (5432 from outside, SSH from an unknown IP, no 5432 on the host); S3 allowed, `iam:CreateUser` denied. |
| T7 | `07_cli_operations.sh` read-only report over EC2, EBS and S3 with `failed commands: 0`. |
| T8 | Stopped container diagnosed and recovered; `kill -9` on the host PID made Docker restart the container (RestartCount 0 to 1). |

**The five problems we fixed**
1. The re-uploaded zip did not replace the old one in CloudShell, so the first redeploy used old code (all layers `CACHED`). Fixed by deleting the old zip first and checking the file list.
2. The snapshot test mounted the wrong disk because `/data` is a whole disk without partitions. Fixed in `06_snapshot_restore.sh`; the script now always deletes the restored volume.
3. The persistence script stopped early because `docker compose exec` read the rest of the script from SSH input. Fixed with `</dev/null`.
4. `docker kill` did not trigger the restart policy (RestartCount stayed 0). We simulated a real crash with `kill -9` on the host PID (`11_crash_restart.sh`).
5. `404` on `/items/`: that address is not a page. We added a redirect to the stock list.

## 5. Common problems and the fix

| Problem | Fix |
|---|---|
| Photo does not open | The presigned link expired after 300 s: reload the item page and open the photo again. |
| Upload fails | The file must be `png`, `jpg`, `jpeg`, `gif` or `webp` and under 3 MB. |
| App not reachable | The instance is stopped or has a new IP: ask Elbasosy for the current IP; fall back to `http://localhost:8080` and the screenshots. |
