{{- define "ledger-api.name" -}}
{{- .Chart.Name -}}
{{- end -}}

{{- define "ledger-api.labels" -}}
app.kubernetes.io/name: {{ include "ledger-api.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Values.image.tag | default .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}

{{- define "ledger-api.selectorLabels" -}}
app.kubernetes.io/name: {{ include "ledger-api.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}
