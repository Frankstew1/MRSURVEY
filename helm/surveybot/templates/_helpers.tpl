{{- /* ============================================================================= */}}
{{- /* SurveyBot Enterprise — Helm helpers                                                  */}}
{{- /* ============================================================================= */}}

{{- /* Common labels */}}
{{- define "surveybot.labels" -}}
helm.sh/chart: {{ include "surveybot.chart" . }}
{{ include "surveybot.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{- /* Selector labels */}}
{{- define "surveybot.selectorLabels" -}}
app.kubernetes.io/name: {{ .Release.Name }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{- /* Chart name */}}
{{- define "surveybot.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- /* Image reference */}}
{{- define "surveybot.image" -}}
{{- $registry := .global.imageRegistry | default .Values.global.imageRegistry -}}
{{- printf "%s/%s:%s" $registry .repository .tag -}}
{{- end }}

{{- /* API fullname */}}
{{- define "surveybot.api.fullname" -}}
{{- printf "%s-%s" .Release.Name .Values.api.name | trunc 63 | trimSuffix "-" -}}
{{- end }}

{{- /* Worker fullname */}}
{{- define "surveybot.worker.fullname" -}}
{{- printf "%s-%s" .Release.Name .Values.worker.name | trunc 63 | trimSuffix "-" -}}
{{- end }}
