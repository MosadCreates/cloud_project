Youssef Mohammed Elbasosy — AWS Compute and Networking

Student ID: 23101518
GitHub: yy0446419-lab
Project: CSE363 Cloud Computing — Inventory Manager on AWS
Milestone: C

1. Responsibility

My assigned responsibility is AWS Compute and Networking.

This area covers the network infrastructure and compute resources required to deploy the Inventory Manager application in the AWS Academy Learner Lab.

2. Existing implementation

The following project files implement the networking and EC2 setup:

- "aws/01_network_and_ec2.sh" — creates the VPC, public and private subnets, route tables, Internet Gateway, security group, key pair, and EC2 instance.
- "aws/02_describe_evidence.sh" — collects VPC, subnet, route table, security group, and EC2 information.
- "aws/09_network_tests.sh" — checks the allowed and blocked network paths.
- "aws/lib.sh" — loads the deployment state and prepares the AWS and SSH test environment.

3. Network architecture

The documented deployment uses:

- AWS Region: "us-east-1"
- VPC CIDR: "10.0.0.0/16"
- Public subnet: "10.0.1.0/24"
- Private subnet: "10.0.2.0/24"
- EC2 instance type: "t3.micro"
- Operating system: Amazon Linux 2023

The public subnet has a default route to the Internet Gateway. The private subnet has no default Internet Gateway route.

4. Security configuration

The security group configuration follows these rules:

- HTTP traffic on port 80 is allowed.
- SSH on port 22 is restricted to the administrator's IP address.
- PostgreSQL port 5432 is not exposed through an inbound security group rule.
- The database container is accessed internally through the Docker Compose network rather than through a publicly published database port.

5. Network validation

The project includes tests for:

1. HTTP access to the application health endpoint.
2. Application-container connectivity to the database.
3. Blocking external access to PostgreSQL.
4. Blocking SSH from an unauthorized source.
5. Confirming that the database port is not published on the EC2 host.

Existing shared outputs are stored in:

- "evidence/aws_vpc_ec2.txt"
- "evidence/network_tests.txt"

These are project evidence files. Their existence does not by itself mean that I personally executed every test.

6. Verification and contribution

My responsibility is to review, understand, and explain the AWS networking and compute implementation, its security boundaries, and its validation scripts.

Any tests I personally execute will be recorded with their actual outputs and execution details.

7. Security notes

- AWS credentials must never be committed.
- Private SSH keys such as ".pem" files must remain local.
- Local deployment state such as "aws/state.env" must not be committed.
- AWS resources must only be created or deleted with the team's approval.
