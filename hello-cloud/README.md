# Hello Cloud

A minimal "hello world" dashboard for smoke-testing a new AWS environment —
networking, load balancer forwarding, instance metadata access, etc.

## What it shows

- Static "Connected to AWS" badge
- Server IP, AWS region, your (client) IP, hostname, and EC2 instance ID —
  pulled from the EC2 Instance Metadata Service (IMDSv2)
- Round-trip latency for the status API call, plus server-side processing time

If it's not running on EC2 (e.g. local dev), the instance metadata fields
fall back to placeholder values instead of failing.

## Run locally

```
python -m venv venv
venv\Scripts\activate       # Windows
pip install -r requirements.txt
python app.py
```

Then open http://localhost:8080

## Run on Amazon Linux (EC2 free tier)

### Easy install

On a fresh Amazon Linux 2 or Amazon Linux 2023 instance (t2.micro/t3.micro is
plenty), run:

```
curl -fsSL https://raw.githubusercontent.com/betterclouds/cloud-tools/main/hello-cloud/deploy/install.sh | bash
```

This installs Python/git if needed, clones this repo to `/opt/cloud-tools`,
sets up a virtualenv, installs a `hello-cloud` systemd service running under
gunicorn, and starts it on port 8080. It's safe to re-run to pull updates and
restart the service.

After it finishes, open port 8080 in the instance's security group (or put
it behind an ALB/NLB) and browse to `http://<instance-ip>:8080`.

Useful commands afterwards:

```
sudo systemctl status hello-cloud     # check it's running
sudo systemctl restart hello-cloud    # restart after config/code changes
sudo journalctl -u hello-cloud -f     # tail logs
```

### Manual install

If you'd rather not pipe a script into bash, the same steps by hand:

```
sudo yum install -y python3 python3-pip git
sudo mkdir -p /opt/cloud-tools && sudo chown ec2-user:ec2-user /opt/cloud-tools
git clone https://github.com/betterclouds/cloud-tools.git /opt/cloud-tools
cd /opt/cloud-tools/hello-cloud
python3 -m venv venv
venv/bin/pip install -r requirements.txt gunicorn
sudo cp deploy/hello-cloud.service /etc/systemd/system/hello-cloud.service
sudo systemctl daemon-reload
sudo systemctl enable --now hello-cloud
```

**Note:** the instance's IAM role doesn't need any permissions for this —
IMDSv2 metadata calls don't require IAM, just network access to
`169.254.169.254` (enabled by default on EC2).
