{{/*
Expand the name of the chart.
*/}}
{{- define "classybites.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "classybites.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "classybites.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "classybites.labels" -}}
helm.sh/chart: {{ include "classybites.chart" . }}
{{ include "classybites.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "classybites.selectorLabels" -}}
app.kubernetes.io/name: {{ include "classybites.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "classybites.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "classybites.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}

{{/*
Return the appropriate apiVersion for HPA
*/}}
{{- define "classybites.hpa.apiVersion" -}}
{{ "autoscaling/v2" }}
{{- end }}

{{/*
Return the appropriate apiVersion for PDB
*/}}
{{- define "classybites.pdb.apiVersion" -}}
{{ "policy/v1" }}
{{- end }}

{{/*
Return the appropriate apiVersion for NetworkPolicy
*/}}
{{- define "classybites.networkpolicy.apiVersion" -}}
{{ "networking.k8s.io/v1" }}
{{- end }}

{{/*
Return the namespace
*/}}
{{- define "classybites.namespace" -}}
{{- default "classybites" .Values.global.namespace }}
{{- end }}

{{/*
Return the environment
*/}}
{{- define "classybites.environment" -}}
{{- default "development" .Values.global.environment }}
{{- end }}
