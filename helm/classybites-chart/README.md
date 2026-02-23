# ClassyBites Helm Chart

A production-ready Helm chart for deploying ClassyBites restaurant ordering microservice on Kubernetes.

## Overview

This Helm chart deploys a complete ClassyBites application stack including:

- **Menu Service** - FastAPI microservice for menu management
- **Order Service** - FastAPI microservice for order processing
- **API Gateway** - NGINX reverse proxy for API routing
- **PostgreSQL** - Shared database with persistent storage

## Prerequisites

- Kubernetes 1.20+
- Helm 3.5+
- `kubectl` configured to access your cluster

## Quick Start

### Install with default values

```bash
helm install classybites ./classybites-chart \
  --namespace classybites \
  --create-namespace
```

### Install for development

```bash
helm install classybites ./classybites-chart \
  -f values-dev.yaml \
  --namespace classybites \
  --create-namespace
```

### Install for production

```bash
helm install classybites ./classybites-chart \
  -f values-prod.yaml \
  --namespace classybites \
  --create-namespace
```

## Values

### Global Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `global.namespace` | `classybites` | Kubernetes namespace |
| `global.environment` | `development` | Environment (development/production) |
| `global.domain` | `classybites.example.com` | Domain for ingress |
| `global.tlsEnabled` | `false` | Enable TLS for ingress |
| `replicaCount` | `3` | Default replica count for services |

### PostgreSQL

| Parameter | Default | Description |
|-----------|---------|-------------|
| `postgres.enabled` | `true` | Deploy PostgreSQL |
| `postgres.image` | `postgres:15-alpine` | PostgreSQL image |
| `postgres.database` | `classybites_db` | Database name |
| `postgres.user` | `classybites_app` | Database user |
| `postgres.password` | `changeme-strong-password-prod` | Database password |
| `postgres.storage.size` | `10Gi` | Storage size |
| `postgres.storage.storageClass` | `standard` | Storage class |

### Menu Service

| Parameter | Default | Description |
|-----------|---------|-------------|
| `menuService.enabled` | `true` | Deploy menu service |
| `menuService.replicaCount` | `3` | Number of replicas |
| `menuService.image.repository` | `classybites/menu-service` | Image repository |
| `menuService.image.tag` | `latest` | Image tag |
| `menuService.hpa.enabled` | `false` | Enable HPA |
| `menuService.hpa.minReplicas` | `2` | Min replicas for HPA |
| `menuService.hpa.maxReplicas` | `5` | Max replicas for HPA |

### Order Service

| Parameter | Default | Description |
|-----------|---------|-------------|
| `orderService.enabled` | `true` | Deploy order service |
| `orderService.replicaCount` | `3` | Number of replicas |
| `orderService.image.repository` | `classybites/order-service` | Image repository |
| `orderService.image.tag` | `latest` | Image tag |
| `orderService.hpa.enabled` | `false` | Enable HPA |
| `orderService.hpa.minReplicas` | `2` | Min replicas for HPA |
| `orderService.hpa.maxReplicas` | `5` | Max replicas for HPA |

### Gateway

| Parameter | Default | Description |
|-----------|---------|-------------|
| `gateway.enabled` | `true` | Deploy gateway |
| `gateway.replicaCount` | `3` | Number of replicas |
| `gateway.image.repository` | `classybites/gateway` | Image repository |
| `gateway.image.tag` | `latest` | Image tag |

### Ingress

| Parameter | Default | Description |
|-----------|---------|-------------|
| `ingress.enabled` | `true` | Deploy ingress |
| `ingress.className` | `nginx` | Ingress class |
| `ingress.hosts[0].host` | `classybites.example.com` | Ingress hostname |
| `ingress.tls.enabled` | `false` | Enable TLS |

## Customization

### Override values from command line

```bash
helm install classybites ./classybites-chart \
  --set menuService.replicaCount=5 \
  --set postgres.storage.size=50Gi \
  --set ingress.enabled=true
```

### Use custom values file

```bash
# Create custom-values.yaml
helm install classybites ./classybites-chart -f custom-values.yaml
```

### Merge multiple values files

```bash
helm install classybites ./classybites-chart \
  -f values-prod.yaml \
  -f values-custom.yaml
```

## Upgrading

### Upgrade to new version

```bash
helm upgrade classybites ./classybites-chart
```

### Upgrade with new values

```bash
helm upgrade classybites ./classybites-chart \
  -f values-prod.yaml \
  --set menuService.image.tag=1.2.3
```

### Check what will change (dry-run)

```bash
helm upgrade classybites ./classybites-chart --dry-run --debug
```

## Rollback

### View release history

```bash
helm history classybites -n classybites
```

### Rollback to previous release

```bash
helm rollback classybites 1 -n classybites
```

## Uninstall

```bash
helm uninstall classybites -n classybites
```

## Troubleshooting

### Check deployment status

```bash
kubectl get all -n classybites
kubectl get pods -n classybites
```

### View logs

```bash
kubectl logs -n classybites -l app=menu-service
kubectl logs -n classybites -l app=order-service
kubectl logs -n classybites -l app=gateway
```

### Check events

```bash
kubectl describe pod -n classybites <pod-name>
kubectl events -n classybites
```

### Port forward for testing

```bash
kubectl port-forward -n classybites svc/gateway 8080:80
curl http://localhost:8080/api/menu
```

## Best Practices

1. **Always set resource requests and limits** - Prevents container eviction
2. **Enable HPA for production** - Auto-scales based on load
3. **Enable PDB for HA** - Protects during cluster maintenance
4. **Use specific image tags** - Never use `latest` in production
5. **Enable network policies** - Zero-trust networking
6. **Use sealed secrets** - Encrypt passwords in Git
7. **Monitor and log** - Use Prometheus, Grafana, ELK

## Development vs Production

### Development (values-dev.yaml)

- 1 replica per service
- Minimal resource requests/limits
- HPA disabled
- PDB disabled
- Network policies disabled
- Debug logging

### Production (values-prod.yaml)

- 3+ replicas per service
- Strict resource requests/limits
- HPA enabled with 3-10 replicas
- PDB enabled (min 2 available)
- Network policies enabled
- INFO logging

## Contributing

To modify this Helm chart:

1. Update `Chart.yaml` version
2. Modify templates in `templates/`
3. Update `values.yaml` with new parameters
4. Test with: `helm lint` and `helm template`
5. Create release notes

## Support

For issues or questions, visit: https://github.com/saiveerateja20001/dinelite

## License

MIT License
