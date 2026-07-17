---
concept: Controller / Monitor / Manager (reconciliation loop, node agent)
source: Kubernetes documentation — Controllers, kube-controller-manager, kubelet
url: https://kubernetes.io/docs/concepts/architecture/controller/
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Kubernetes — Controllers & Kubelet (→ d-05 #controller, #monitor, #manager)

## Controllers (verbatim) → d-05 #controller
URL: https://kubernetes.io/docs/concepts/architecture/controller/
> "In Kubernetes, controllers are control loops that watch the state of your cluster, then make or request changes where needed. Each controller tries to move the current cluster state closer to the desired state."
> "The Job controller does not run any Pods or containers itself. Instead, the Job controller tells the API server to create or remove Pods."

## kube-controller-manager (verbatim) → d-05 #manager, #controller
URL: https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/
> "The Kubernetes controller manager is a daemon that embeds the core control loops... a control loop is a non-terminating loop that regulates the state of the system. ... a controller is a control loop that watches the shared state of the cluster through the apiserver and makes changes attempting to move the current state towards the desired state."
> Examples: replication controller, endpoints controller, namespace controller, node controller, deployment-controller, statefulset-controller, etc.

## kubelet (verbatim) → d-05 #monitor (node agent)
URL: https://kubernetes.io/docs/reference/node/kubelet-sync-loop/
> "The kubelet is the primary 'node agent' that creates and watches Pods on each node. The kubelet runs a sync loop that periodically reconciles the desired state (a Pod spec) with the actual state of the running containers."
> "PLEG (Pod Lifecycle Event Generator): The kubelet needs to know when containers start, stop, or fail. It relies on a component called PLEG to periodically poll the runtime for the standard state of all containers."
> "Container Runtime Interface (CRI): ... the kubelet uses the CRI to talk to a container runtime (like containerd or CRI-O). The kubelet acts as the client, instructing the runtime to create a 'pod sandbox'..."

## Significance
Kubernetes popularized the **Controller = reconciliation loop** role name (desired vs actual state), the **Manager** aggregating many controllers, and kubelet as a **Monitor/Watchdog** for node-level pod health. Cross-ref d-05 #watchdog (below) and OCI containers (#container).

Real-world exemplar repo: kubernetes/kubernetes (GitHub); controller-runtime (kubernetes-sigs/controller-runtime) for the Operator pattern.
