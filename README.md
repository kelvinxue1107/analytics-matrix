# OpenSearch AIOps Analytics Matrix

This repository contains the Infrastructure-as-Code (Ansible) and Kubernetes deployment manifests to provision an end-to-end AIOps telemetry ingestion and root-cause analysis workflow using OpenSearch.

## Architecture Components

The stack leverages the following core components:

1. **Virtual Machine Provisioning (KVM)**
   - Ansible playbooks to provision Ubuntu VMs on KVM with PCIe passthrough for NVIDIA GPU.
   - Setup for a lightweight Kubernetes cluster (K3s).
   - Setup for a dedicated OpenSearch stateful node.

2. **Ingestion Pipeline**
   - **Grafana Alloy**: Scrapes host-level metrics (Prometheus format) and container logs, converting them to OpenTelemtry (OTel).
   - **OpenSearch Data Prepper**: Receives OTel signals and runs them through a `text_embedding` processor to seamlessly generate vector embeddings for all log lines before sinking to OpenSearch.

3. **Offline Model Serving (Local GPU)**
   - **Text Embeddings Inference (TEI)**: Serves `sentence-transformers/all-MiniLM-L6-v2` for high-throughput semantic vector generation.
   - **vLLM**: Serves `Qwen-2.5-Coder` (or selected LLM) providing an OpenAI-compatible API to perform Root Cause Analysis (RCA) queries across the vector-retrieved logs.
   - **Amazon Chronos (FastAPI Custom Image)**: Time-series foundation model wrapper serving anomaly detection and forecasting for collected Prometheus metrics.

## Repository Structure

```text
├── ansible/
│   ├── inventory.yml 
│   └── playbooks/
│       ├── provision_kvm.yml 
│       ├── install_opensearch.yml 
│       └── install_k8s.yml 
└── k8s/
    ├── alloy/
    │   ├── config.river 
    │   └── deployment.yaml
    ├── data-prepper/
    │   ├── pipeline.yaml 
    │   └── deployment.yaml
    └── model-serving/
        ├── vllm.yaml 
        ├── tei.yaml 
        ├── chronos-fastapi.py 
        ├── chronos-Dockerfile 
        └── chronos-deployment.yaml 
```

## Quick Start

1. Define your host and IP ranges in `ansible/inventory.yml`.
2. Run the provisioning scripts from the Ansible control node:
   ```bash
   ansible-playbook -i ansible/inventory.yml ansible/playbooks/provision_kvm.yml
   ansible-playbook -i ansible/inventory.yml ansible/playbooks/install_opensearch.yml
   ansible-playbook -i ansible/inventory.yml ansible/playbooks/install_k8s.yml
   ```
3. Load the model serving manifests into your newly provisioned K3s cluster:
   ```bash
   kubectl apply -f k8s/model-serving/
   kubectl apply -f k8s/data-prepper/
   kubectl apply -f k8s/alloy/
   ```

## License
MIT
