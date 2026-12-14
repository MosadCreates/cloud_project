# Mohamed Abdin Hegazy (23101465) - Docker and deployment

## Contribution log

| Task | Date | Commit / evidence |
|---|---|---|
| Wrote the multi-stage Dockerfile (slim base, non-root user, HEALTHCHECK) | 2026-12-04 | Dockerfile; evidence/docker_image_comparison.txt (1630 / 254 / 258 MiB) |
| Wrote compose.yaml: app + db services, depends_on service_healthy, restart unless-stopped, database port not published, DB_DATA_PATH switch to the EBS bind mount | 2026-12-04 | compose.yaml, .env.example, .dockerignore |
| Deployment script aws/05_deploy_app.sh: builds and starts the stack on EC2, creates .env on the server with random secrets | 2026-12-04 | aws/05_deploy_app.sh |
| Persistence and failure test aws/10_persistence_and_failure.sh: data survives container recreation (7 items before and after) | 2026-12-04 | evidence/persistence_and_failure.txt |
| Crash-restart test aws/11_crash_restart.sh: kill -9 on the host PID, container returns healthy, RestartCount 0 to 1 | 2026-12-04 | aws/11_crash_restart.sh |
| Ported the stack for the optional Azure bonus (same containers, Azure VM) | 2026-12-05 | Azure bonus package |

## AI-assistance statement (one sentence)

I personally ran the Docker build, the Compose stack and the deployment, persistence and crash-restart scripts, and I can explain the Dockerfile, compose.yaml, health checks, restart policy and the EBS bind mount.
