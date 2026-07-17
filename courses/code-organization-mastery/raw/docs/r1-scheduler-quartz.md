---
concept: Scheduler
source: Quartz Scheduler (quartz-scheduler.org) + Spring Boot Quartz integration
url: https://www.quartz-scheduler.org/documentation/quartz-2.4.x/configuration/ConfigJDBCJobStoreClustering.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Quartz clustering docs:
"Quartz's clustering features bring both high availability and scalability to your
scheduler via fail-over and load balancing functionality. Clustering currently only works
with the JDBC-Jobstore ... and essentially works by having each node of the cluster share
the same database. ... Each node in the cluster MUST have a unique instanceId ... by
placing 'AUTO' as the value of this property."

Spring Boot docs (docs.spring.io/spring-boot/reference/io/quartz.html):
"Spring Boot offers several conveniences for working with the Quartz scheduler, including
the spring-boot-starter-quartz starter. If Quartz is available, a Scheduler is
auto-configured (through the SchedulerFactoryBean abstraction)."

Cross-domain confirmation (Kubernetes kube-scheduler): the control-plane component that
"assigns pods to nodes based on resource constraints" using a pluggable framework
(PreFilter, Filter, Bind extension points). Celery Beat: "a scheduler for Celery that runs
as a single-process service to trigger periodic tasks."

Evidence for "Scheduler": a component that decides WHEN (and sometimes WHERE) work runs —
firing jobs on triggers/cron, or placing tasks on resources. Distinguishing trait vs
Executor: the Scheduler chooses timing/placement; the Executor performs the run.
