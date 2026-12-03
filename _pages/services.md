---
title: "Service & Teaching"
permalink: /services/
author_profile: true
layout: single
---
{%- comment -%}
  Content lives in _data/services.yml; styles are the .svc rules in assets/css/main.scss.
  Markdown links in "detail" fields to other sites get target="_blank" below.
{%- endcomment -%}
{%- assign d = site.data.services -%}
{%- assign ext_from = '<a href="http' -%}
{%- assign ext_to = '<a target="_blank" rel="noopener noreferrer" href="http' -%}

<h2 class="svc-heading" id="organization">Organization</h2>
<div class="svc-timeline">
{%- for o in d.organization %}
<div class="svc-row">
<div class="svc-row__date">{{ o.date }}</div>
<div class="svc-row__body">
<div class="svc-row__title">{% include link.html url=o.url text=o.name %}<span class="svc-tag svc-tag--role">{{ o.role }}</span></div>
<p class="svc-row__detail">{{ o.detail }}</p>
</div>
</div>
{%- endfor %}
</div>

<h2 class="svc-heading" id="talks">Talks &amp; Outreach</h2>
<div class="svc-timeline">
{%- for t in d.talks %}
<div class="svc-row">
<div class="svc-row__date">{{ t.date }}</div>
<div class="svc-row__body">
<div class="svc-row__title">{% if t.url %}{% include link.html url=t.url text=t.name %}{% else %}{{ t.name }}{% endif %}<span class="svc-tag svc-tag--{{ t.type }}">{{ t.label }}</span></div>
<p class="svc-row__detail">{{ t.detail | markdownify | remove: "<p>" | remove: "</p>" | strip | replace: ext_from, ext_to }}{% if t.place %}<span class="svc-row__place"> · {{ t.place }}</span>{% endif %}</p>
</div>
</div>
{%- endfor %}
</div>

<h2 class="svc-heading" id="reviewing">Reviewing</h2>
<div class="svc-review">
{%- for g in d.reviewing %}
<div class="svc-review__group">
<div class="svc-review__label">{{ g.group }}</div>
<div class="svc-chips">
{%- for v in g.venues %}
{%- capture chip %}<strong>{{ v.name }}</strong>{% if v.years %} <span class="svc-chip__years">{{ v.years }}</span>{% endif %}{% endcapture -%}
{% include link.html url=v.url text=chip class="svc-chip" %}
{%- endfor %}
</div>
</div>
{%- endfor %}
</div>

<h2 class="svc-heading" id="supervision">Student Supervision at EPFL</h2>
<div class="svc-students">
{%- for s in d.students %}
<article class="svc-student">
<div class="svc-student__head">{% include link.html url=s.url text=s.name class="svc-student__name" %}<span class="svc-student__years">{{ s.years }}</span></div>
<div class="svc-student__type">{{ s.type }}</div>
<p class="svc-student__title">{{ s.title }}</p>
{%- if s.outcomes %}
<div class="svc-chips">
{%- for o in s.outcomes %}
{%- capture label %}{% if o.icon %}<span class="svc-outcome__icon" aria-hidden="true">{{ o.icon }}</span>{% endif %}<span>{{ o.text }}</span>{% endcapture -%}
{% if o.url %}{% include link.html url=o.url text=label class="svc-outcome" %}{% else %}<span class="svc-outcome">{{ label }}</span>{% endif %}
{%- endfor %}
</div>
{%- endif %}
</article>
{%- endfor %}
</div>

<h2 class="svc-heading" id="teaching">Teaching Assistance at EPFL</h2>
<p class="svc-legend"><span class="svc-term svc-term--ta">TA</span> Teaching assistant (PhD) &nbsp;·&nbsp; <span class="svc-term svc-term--sa">SA</span> Student assistant</p>
<div class="svc-courses">
{%- for c in d.teaching %}
<div class="svc-course">
<div class="svc-course__name">{% include link.html url=c.url text=c.name %} <span class="svc-course__code">{{ c.code }}</span></div>
<div class="svc-chips">
{%- for t in c.terms %}
<span class="svc-term svc-term--{{ t.role | downcase }}">{{ t.term }} · {{ t.role }}</span>
{%- endfor %}
</div>
</div>
{%- endfor %}
</div>
