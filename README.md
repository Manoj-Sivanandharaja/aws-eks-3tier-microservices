# 3-Tier Containerized Web Application on Amazon EKS

A 3-tier web application packaged with multi-stage Docker builds, stored in **Amazon ECR**, orchestrated on **Amazon EKS (Kubernetes 1.37)**, exposed via the **AWS Load Balancer Controller (ALB)**, and backed by **Redis** and **Amazon RDS PostgreSQL**.

## Architecture Overview

![Architecture Diagram](docs/images/architecture-diagram.webp)
- **Ingress & Edge Routing:** Internet-facing AWS Application Load Balancer (`target-type: ip`) provisioned via Kubernetes `Ingress`, routing `/` to Nginx and `/api/*` to the Flask API.
- **Presentation Tier:** Nginx (`nginx:1.27-alpine`) serving a health-check dashboard across 2 pod replicas.
- **Application Tier:** Python 3.12 Flask + Gunicorn REST API built with a multi-stage `Dockerfile` (non-root `appuser`), deployed across 2 pod replicas with resource requests and limits.
- **Caching & Data Tier:** In-cluster Redis (`redis:7.4-alpine`) tracking request counters and a private-subnet **Amazon RDS PostgreSQL** (`db.t4g.micro`) instance isolated via security group rules allowing port `5432` strictly from EKS worker nodes.

## Project Structure
```text
eks-3tier-app/
├── backend/          # Multi-stage Dockerfile, requirements.txt, Flask API (app.py)
├── frontend/         # Alpine Nginx Dockerfile & dashboard (index.html)
├── k8s/              # ConfigMap/Secret, Redis, Backend, Frontend & ALB Ingress YAML
└── docs/images/      # Deployment & verification screenshots
```

## Deployment Walkthrough
1. **Build & Push Images to Amazon ECR:** Build multi-stage backend and frontend images and push `:v1` tags to private ECR repositories in `ap-south-1`.
2. **Provision EKS & Private RDS:** Create the `three-tier-eks` cluster (`v1.37`, `2x t3.small` managed nodes) via `eksctl` and launch `three-tier-postgres` (`db.t4g.micro`) in private subnets.
3. **Configure ALB Controller (IRSA + Helm):** Associate the IAM OIDC provider, attach `AWSLoadBalancerControllerIAMPolicy`, and deploy `aws-load-balancer-controller` via Helm.
4. **Deploy & Verify:** Apply `k8s/` manifests (`kubectl apply -f k8s/`) and verify end-to-end connectivity via `curl -i http://<ALB_DNS_NAME>/api/health`.

## Verification Screenshots
| Component | Screenshot |
| :--- | :--- |
| **Live App & Redis/RDS Health Check** | ![App Health Check](docs/images/app-health-check.png) |
| **Kubernetes Pods, Services & ALB Ingress** | ![Kubernetes Resources](docs/images/kubectl-pods-ingress.png) |
| **AWS Application Load Balancer (Active)** | ![AWS ALB](docs/images/aws-alb-active.png) |
| **Amazon EKS Cluster (v1.37)** | ![EKS Cluster](docs/images/eks-cluster-overview.png) |
| **Amazon RDS PostgreSQL (Private Subnets)** | ![RDS Instance](docs/images/rds-postgres-instance.png) |

## Cost Management & Cleanup
All AWS resources were torn down immediately after verification (`kubectl delete -f k8s/`, RDS deletion, `eksctl delete cluster`, and ECR repository cleanup) to eliminate ongoing control plane and NAT Gateway charges.
