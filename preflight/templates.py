"""Branded printable HTML report templates for signage preflight."""
from datetime import datetime
from html import escape

def safe_json(value):
    """Convert value to JSON-safe string representation."""
    if isinstance(value, (str, int, float, bool)):
        return escape(str(value))
    if isinstance(value, list):
        items = [safe_json(item) for item in value]
        return '[{}]'.format(','.join(items)) if items else '[]'
    if isinstance(value, dict):
        pairs = ['{}: {}'.format(escape(str(k)), safe_json(v)) for k, v in value.items()]
        return '{{{}}}'.format(', '.join(pairs))
    return escape(str(value))

def render_template(template_str, context, css_rules=None):
    from jinja2 import Template, Environment
    env = Environment()
    env.globals['safe_json'] = safe_json
    template = env.from_string(template_str)
    return template.render(**context) if context else ""

# Base CSS with print-optimized styles and branding
BASE_CSS = """
:root {
  --brand-primary: #667eea;
  --brand-secondary: #764ba2;
  --brand-accent: #f093fb;
  --status-success: #28a745;
  --status-error: #dc3545;
  --status-warning: #ffc107;
}

body {
  font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
  line-height: 1.5;
  color: #333;
}

.container {
  max-width: 800px;
  margin: 2rem auto;
  padding: 0 1rem;
}

header {
  text-align: center;
  border-bottom: 3px solid var(--brand-primary);
  padding-bottom: 2rem;
  margin-bottom: 2rem;
}

h1 { color: var(--brand-primary); margin: 0; font-size: 2rem; }
.subtitle { color: #666; font-size: 0.9rem; }
.company-text { color: var(--brand-secondary); font-weight: 500; }

.section {
  margin: 2rem 0;
  padding: 1.5rem;
  border: 2px solid #e1e5ee;
  border-radius: 12px;
  background: #fff;
}

section-title {
  color: var(--brand-primary);
  font-size: 1.3rem;
  margin-top: 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

section-title::before {
  content: '';
  display: inline-block;
  width: 4px;
  height: 1.2em;
  background: var(--brand-secondary);
  border-radius: 2px;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin: 1rem 0;
}

th, td {
  padding: 0.85rem 0.75rem;
  text-align: left;
  border-bottom: 1px solid #e1e5ee;
}

th {
  background-color: var(--brand-primary);
  color: white;
  font-weight: 600;
  white-space: nowrap;
}

tr:hover td {
  background-color: #f8f9fa;
}

.status-match { color: var(--status-success); }
.status-mismatch { color: var(--status-error); }
.status-unknown { color: #856404; }

.file-block {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
  border-left: 4px solid var(--brand-primary);
}

footer {
  text-align: center;
  color: #666;
  font-size: 0.85rem;
  margin-top: 3rem;
  padding-top: 2rem;
  border-top: 2px solid #e1e5ee;
}

.followup-section {
  background: linear-gradient(135deg, #fff3cd 0%, #ffecb5 100%);
  border: 2px solid #ffc107;
  margin-top: 2rem;
}

followup-title {
  color: #856404;
  font-weight: bold;
}

.file-hash-row {
  font-size: 0.85rem;
  color: #666;
  word-break: break-all;
}

.rule-icon {
  font-size: 1.2rem;
  margin-right: 0.5rem;
}

.print-break {
  page-break-before: always;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.summary-card {
  padding: 1rem;
  border-radius: 8px;
  text-align: center;
}

.summary-card.match {
  background: #d4edda;
  border: 2px solid var(--status-success);
}

.summary-card.fail {
  background: #f8d7da;
  border: 2px solid var(--status-error);
}

.summary-card total {
  background: #e7f3ff;
  border: 2px solid var(--brand-primary);
}

.summary-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: var(--brand-primary);
}

.summary-label {
  font-size: 0.85rem;
  color: #666;
}
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; style unsafe-inline;">
  <title>{% if report.title %}{{ report.title }}{% else %}Signage Video Preflight Report{% endif %}</title>
  <style>
    {{ base_css }}
    {% for rule in extra_rules %}{{ rule }}{% endfor %}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>{% if report.title %}{{ report.title }}{% else %}Signage Video Preflight Report{% endif %}</h1>
      <p class="subtitle">Metadata validation for digital signage video delivery</p>
      {% if report.company or report.client %}
      <p class="company-text">
        {% if report.company %}{{ report.company }}{% endif %}{% if report.client and not report.company %}- {{ report.client }}{% endif %}
      </p>
      {% endif %}
    </header>

    {% if report.metadata %}
    <div class="section">
      <h2 class="section-title">Project Information</h2>
      <table>
        <tr><th>Date</th><td>{{ report.metadata.date }}</td></tr>
        {% if report.metadata.profile_id %}<tr><th>Profile ID</th><td>{{ report.metadata.profile_id }}</td></tr>{% endif %}
        {% if report.metadata.profile_version %}<tr><th>Profile Version</th><td>{{ report.metadata.profile_version }}</td></tr>{% endif %}
        <tr><th>Total Files</th><td class="summary-value">{{ report.metadata.file_count | int }}</td></tr>
        <tr><th>Report Status</th><td style="color: {% if report.summary.matches > 0 else 'var(--status-error)' %}; font-weight: bold;">{{ report.summary.overall }}</td></tr>
      </table>
    </div>
    {% endif %}

    {% for file in report.files %}
    <div class="section">
      <h2 class="section-title">{{ file.file | default('Unknown') }}</h2>
      
      {% if file.playback_verification %}
      <p><strong>Playback Verification:</strong> {{ file.playback_verification }}</p>
      {% endif %}

      <table>
        {% for finding in file.findings %}
        <tr>
          <th>{{ finding.rule }}</th>
          <td style="color: '{% if finding.status == 'match' %}var(--status-success){% elif finding.status == 'mismatch' %}var(--status-error){% else %}var(--status-warning){% endif %}; font-weight: bold; text-transform: uppercase;">
            {{ finding.status }}<br>
            Observed: {{ safe_json(finding.observed) }}<br>
            Expected: {{ safe_json(finding.expected) }}{% if finding.reason %}<br><em style="color: #666">Reason: {{ finding.reason }}</em>{% endif %}
          </td>
        </tr>
        {% endfor %}
      </table>
    </div>
    {% endfor %}

    {% if report.files %}
    <footer>
      <p><strong>Summary:</strong></p>
      <ul style="list-style: none; padding-left: 0;">
        <li>Total files checked: {{ report.metadata.file_count | int }}</li>
        <li>Passed (all rules match): {{ report.summary.matches }}</li>
        <li>Failed (mismatches found): {{ report.summary.failures }}</li>
        {% if report.summary.unknowns > 0 %}<li>Unknown values: {{ report.summary.unknowns }}{% endif %}</li>
      </ul>
    </footer>

    {% if report.findings | selectattr('reason') | list | length > 0 %}
    <div class="section following-section">
      <h2 class="section-title followup-title">⚠️ Follow-up Required</h2>
      <table>
        <tr><th>File</th><th>Issue</th><th>Reason</th></tr>
        {% for finding in report.findings | selectattr('reason') %}
        <tr style="background-color: #fff3cd;">
          <td>{{ finding.file }}</td>
          <td>{{ finding.rule }}: {{ finding.status | upper }}</td>
          <td><em>{{ finding.reason }}</em></td>
        </tr>
        {% endfor %}
      </table>
    </div>
    {% endif %}
    {% endif %}

    <footer>
      <p><strong>Report Generated By:</strong> Signage Video Preflight</p>
      <p style="font-size: 0.8rem;">⚠️ This is a metadata screening tool only. Actual playback verification not performed.</p>
      {% if report.disclaimer %}<br>{{ report.disclaimer }}{% endif %}
    </footer>
  </div>

  <!-- Print styles -->
  <style media="print">
    @page { margin: 1in; }
    body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
    .container { max-width: 100%; padding: 0; }
    table, th, td { border: 1px solid #ddd; }
    th, td { padding: 6px !important; }
    {% for i in range(loop.last) %}section:nth-child(n+{{ loop.index }}):nth-last-child(-n+2) { page-break-inside: avoid; }{% endfor %}
  </style>
</body>
</html>
"""

def safe_json(value):
    """Convert value to JSON-safe string representation."""
    if isinstance(value, (str, int, float, bool)):
        return html.escape(str(value))
    if isinstance(value, list):
        items = [safe_json(item) for item in value]
        return '[{}]'.format(','.join(items)) if items else '[]'
    if isinstance(value, dict):
        pairs = ['{}: {}'.format(html.escape(str(k)), safe_json(v)) for k, v in value.items()]
        return '{{{}}}'.format(', '.join(pairs))
    return html.escape(str(value))

def render_template(template_str, context, css_rules=None):
    env = Environment()
    env.globals['safe_json'] = safe_json
    template = env.from_string(template_str)
    return template.render(**context) if context else ""

