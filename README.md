# Hostwatch
 
Hostwatch is a small Python web service that reports the load, memory and disk use of the machine it runs on. It also has a `/healthz` endpoint that returns 200 when the machine is healthy and 503 when the disk is over its limit.
 
The app is deliberately simple. I built this project to practice everything around it: Linux services, Bash, Docker, CI/CD and Terraform.
 
## How a commit reaches production
 
1. I push a branch and open a pull request.
2. GitHub Actions runs the unit tests, lints the shell scripts, then builds the Docker image and checks that it starts and reports healthy.
3. When the pull request is merged to `main`, the same checks run again. If they pass, GitHub Actions publishes an image to GitHub Container Registry, tagged with the commit SHA.
4. I set staging's `version` to that SHA in `infra/terraform.tfvars` and run `terraform apply`.
5. I run the health check against staging.
6. If it passes, I give production the same SHA and apply again. Production gets the same published image that ran on staging.
 
| Environment | Port | Runs as |
| --- | --- | --- |
| Linux service | 8085 | systemd service |
| Staging | 8081 | Docker container, managed by Terraform |
| Production | 8082 | Docker container, managed by Terraform |
 
All three run on one Ubuntu machine. The Linux service is separate from the release process above. A systemd timer checks it every minute.
 
## Releasing a version
 
Get the SHA of the commit to release, and make sure its GitHub Actions run passed:
 
```bash
git rev-parse HEAD
```
 
Set it as staging's `version` in `infra/terraform.tfvars`, then apply and check:
 
```bash
cd infra
terraform plan
terraform apply
cd ..
./scripts/healthcheck.sh http://localhost:8081/healthz
```
 
If staging is healthy, set the same SHA for production, apply again and check port 8082. Then commit `terraform.tfvars`, so the repo records what is running.
 
## Rolling back
 
Put the previous SHA back in `infra/terraform.tfvars`, then run `terraform apply` and the health check. Nothing is rebuilt, because the older image is still in the registry.
 
To find the previous SHA:
 
```bash
git log -p -- infra/terraform.tfvars
```
 
## A problem I debugged
 
**Symptom:** After a restart, Hostwatch stopped answering on port 8085. `systemctl restart` had shown no error, but `systemctl status hostwatch` showed the service failing and restarting over and over.
 
**Finding the cause:** `journalctl -u hostwatch` showed `Permission denied` when Python tried to open `hostwatch.py`. `ls -l` showed the file's mode was `600`, so only root could read it. The service runs as its own `hostwatch` user, which could not.
 
**Fix:** I made the file readable again with `sudo chmod 644 /opt/hostwatch/hostwatch.py`. systemd was still retrying, so the service recovered on its own.
 
**What I learned:** `systemctl restart` only confirms that the process was launched, not that the app works. A health check after every change catches what the restart command does not.
 
## What I would do differently in production
 
- **Separate machines:** Staging and production share one computer here, so one failure could take down both.
- **No downtime during releases:** Terraform removes the old container before starting the new one. I would run several copies behind a load balancer and replace them one at a time.
- **Shared Terraform state:** The state file is on my machine. I would store it remotely, with locking, so a team could deploy safely.
- **Automated deploys:** I run `terraform apply` by hand. I would run it from the pipeline, with an approval step before production.
- **Publish the image that was tested:** The pipeline builds one image to test and another to publish from the same commit. I would test and publish the same one.
- **Monitoring and alerts:** A failed check only shows up in the logs. I would collect metrics and send an alert when something breaks.
 
