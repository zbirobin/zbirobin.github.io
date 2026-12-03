---
title: "MIAM"
permalink: /publications/miam/
author_profile: false
layout: splash
sidebar: false

custom_css:
  - "academic_template/bulma.min.css"
  - "academic_template/bulma-carousel.min.css"
  - "academic_template/bulma-slider.min.css"
  - "academic_template/index.css"
  - "academic_template/fontawesome.all.min.css"

custom_js:
  - "academic_template/bulma-carousel.min.js"
  - "academic_template/bulma-carousel.js"
  - "academic_template/bulma-slider.min.js"
  - "academic_template/bulma-slider.js"
  - "academic_template/index.js"
  - "academic_template/fontawesome.all.min.js"
---

<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">

<link rel="stylesheet"
      href="https://cdn.jsdelivr.net/npm/academicons@1.9.4/css/academicons.min.css"
      integrity="sha384-FQC0RRnwLGAeE0vz3BXhosES7aq6v3cZlK1KJ71Z5gB8HuF6I4BhJwkdoUJ0W6qL"
      crossorigin="anonymous">

  <!-- Scroll to Top Button -->
  <button class="scroll-to-top" onclick="scrollToTop()" title="Scroll to top" aria-label="Scroll to top">
    <i class="fas fa-chevron-up"></i>
  </button>

  <!-- More Works Dropdown -->
<!-- <div class="more-works-container tooltip" data-tooltip="More publications">
  <a href="https://www.epfl.ch/labs/eceo/eceo/publications" 
     target="_blank" 
     rel="noopener noreferrer">
    <button class="more-works-btn">
      <img src="{{ '/assets/images/academic_template/eceo.png' | relative_url }}" width="70" alt="Icon" class="btn-icon">
    </button>
  </a>
</div> -->

<main id="main-content">
  <section class="hero">

<div class="hero-body">
<div class="container is-max-desktop">
<div class="columns is-centered">
<div class="column has-text-centered">
<div class="hero-text-wrapper">
<!-- TODO: Replace paper name and authors -->
<h1 class="title is-1 publication-title">MIAM</h1>
<h2 class="title is-2 publication-title">Modality Imbalance-Aware Masking for Multimodal Ecological Applications</h2>

<div class="is-size-6 publication-authors">
  <span class="author-block stacked">
    <img class="author-avatar" src="/assets/images/authors/thumbs/robin.webp" alt="Robin Zbinden">
    <a href="/" target="_blank" style="text-decoration:none;">Robin Zbinden*</a>
  </span>
  <span class="author-block stacked">
    <img class="author-avatar" src="/assets/images/authors/thumbs/wesley.webp" alt="Wesley Monteith-Finas">
    <a href="https://www.linkedin.com/in/wesley-monteith-959bab237/?originalSubdomain=ch" target="_blank" style="text-decoration:none;">Wesley Monteith-Finas*</a>
  </span>
  <span class="author-block stacked">
    <img class="author-avatar" src="/assets/images/authors/thumbs/gencer.webp" alt="Gencer Sumbul">
    <a href="https://scholar.google.com/citations?user=beJ28JMAAAAJ&hl=tr" target="_blank" style="text-decoration:none;">Gencer Sumbul</a>
  </span>
  <span class="author-block stacked">
    <img class="author-avatar" src="/assets/images/authors/thumbs/nina.webp" alt="Nina van Tiel">
    <a href="https://scholar.google.com/citations?user=pCOoHuAAAAAJ&hl=en" target="_blank" style="text-decoration:none;">Nina van Tiel</a>
  </span>
  <span class="author-block stacked">
    <img class="author-avatar" src="/assets/images/authors/thumbs/chiara.webp" alt="Chiara Vanalli">
    <a href="https://chiaravanalli.weebly.com/" target="_blank" style="text-decoration:none;">Chiara Vanalli</a>
  </span>
  <span class="author-block stacked">
    <img class="author-avatar" src="/assets/images/authors/thumbs/devis.webp" alt="Devis Tuia">
    <a href="https://scholar.google.com/citations?hl=en&user=p3iJiLIAAAAJ" target="_blank" style="text-decoration:none;">Devis Tuia</a>
  </span>
  </div>
  <div class="is-size-5 publication-authors" style="margin-top: -2rem;">
  <span class="author-block"><br>ICLR 2026</span>
  </div>
  <p class="eql-cntrb" style="margin-top: -1rem;">* Equal contribution</p>
</div>

<!-- TODO: Replace with your pdf, supplementary, github, etc. -->
<!--  To delete a block if not applicable: from span class="link-block" to </span>.  -->
<div class="column has-text-centered">
<div class="publication-links">
  <span class="link-block">
    <a href="https://openreview.net/forum?id=oljjAkgZN4" target="_blank"
      class="external-link button is-normal is-rounded is-dark">
      <span class="icon">
        <i class="fas fa-file-pdf"></i>
      </span>
      <span>Paper</span>
    </a>
  </span>

  <span class="link-block">
    <a href="https://github.com/zbirobin/MIAM" target="_blank"
      class="external-link button is-normal is-rounded is-dark">
      <span class="icon">
        <i class="fab fa-github"></i>
      </span>
      <span>Code</span>
    </a>
  </span>

  <span class="link-block">
    <a href="https://huggingface.co/zbirobin/MIAM" target="_blank"
      class="external-link button is-normal is-rounded is-dark">
      <span class="icon">
        <i class="fas fa-download"></i>
      </span>
      <span>Data</span>
    </a>
  </span>

  <span class="link-block">
    <a href="/assets/pdf/MIAM/MIAM_ICLR.pdf" target="_blank"
      class="external-link button is-normal is-rounded is-dark">
      <span class="icon">
        <i class="fas fa-image"></i>
      </span>
      <span>Poster</span>
    </a>
  </span>

  <span class="link-block">
    <a href="https://iclr.cc/virtual/2026/poster/10007377" target="_blank"
      class="external-link button is-normal is-rounded is-dark">
      <span class="icon">
        <i class="fas fa-play"></i>
      </span>
      <span>Video</span>
    </a>
  </span>

</div> <!-- publication-links -->
</div> <!-- column has-text-centered -->

</div> <!-- column -->
</div> <!-- columns -->
</div> <!-- container -->
</div> <!-- hero-body -->

  </section>
</main>


<style>
  /* the site theme sets every table to display:block; width:100%, which pins content left */
  .results-table { font-size: 0.95rem; display: table !important; width: auto !important; margin: 0 auto !important; }
  .results-table th, .results-table td { padding-left: 0.9rem !important; padding-right: 0.9rem !important; }
  .results-table th, .results-table td { text-align: center !important; vertical-align: middle; }
  .results-table th:first-child, .results-table td:first-child { text-align: left !important; white-space: nowrap; }
  .results-table tr.is-ours td { background: #f3edf8; }
  .results-table tr.is-oracle td { color: var(--text-light); font-style: italic; }
  .table-note { font-size: 0.85rem; color: var(--text-secondary); margin-top: -0.75rem; }
  .figure-caption { font-size: 0.85rem; color: var(--text-secondary); margin-top: 8px; line-height: 1.5; }
  .page-figure { margin: 2rem 0; }
  .page-figure img { max-width: 100%; height: auto; display: block; margin: 0 auto; }
  .definition-box {
    text-align: left;
    background: #f8f5fb;
    border: 1px solid #e6dcef;
    border-left: 4px solid #7c4fa0;
    border-radius: 8px;
    padding: 1.1rem 1.3rem 1.2rem;
    margin: 0.5rem 0 2rem;
    font-size: 1rem;
    line-height: 1.7;
    color: var(--text-secondary);
  }
  .definition-box p { margin: 0; }
  .definition-box .definition-label {
    display: block;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #7c4fa0;
    margin-bottom: 0.5rem;
  }
  .definition-box .figure-caption { text-align: left; }
  .definition-box .page-figure img { box-shadow: none; }
  @media screen and (max-width: 768px) {
    .definition-box { padding: 0.9rem 1rem 1rem; font-size: 0.95rem; }
  }
  /* flex columns default to min-width:auto and would grow past the screen
     (then get clipped by the hero's overflow:hidden) instead of letting the table scroll */
  .columns > .column { min-width: 0; }
  @media screen and (max-width: 768px) {
    .results-table { font-size: 0.85rem; }
    .results-table th, .results-table td { padding-left: 0.45rem !important; padding-right: 0.45rem !important; }
    .results-table th:first-child, .results-table td:first-child { white-space: normal; }
  }
</style>

<section class="section" style="padding-top: 0rem;">
  <div class="container is-max-desktop">
    <div class="columns is-centered has-text-centered">
      <div class="column is-four-fifths">
        <h2 class="title is-3">TL;DR</h2>

        <div class="content has-text-justified">
          <p>
            In multimodal models, one strong modality often dominates training and the others end up under-used.
            <strong>MIAM (Modality Imbalance-Aware Masking)</strong> is a masking strategy that hides each modality more or less often during training, depending on how well and how fast it is being learned.
            This makes models more robust to missing data, and lets you evaluate them on <strong><em>any combination of input <span class="token-term" data-token-definition="A token is the smallest input unit processed by the model (for example, one tabular variable, one time step, or one image patch).">tokens</span></em></strong> to see what each variable, time segment or image patch contributes.
          </p>
        </div>

        <div class="page-figure">
          <img src="{{ '/assets/images/miam/miam_main.png' | relative_url }}" alt="MIAM overview figure" loading="lazy">
          <p class="figure-caption has-text-justified">
            <strong>Overview of MIAM.</strong>
            <strong>(Left)</strong> Each token of modality <em>m</em> is masked with probability <strong>p</strong><em><sub>m</sub></em>, sampled from a mixture of product beta distributions.
            <strong>(Right)</strong> The distribution parameters are modulated by <em>ρ<sub>s<sub>m</sub></sub></em> and <em>ρ<sub>d<sub>m</sub></sub></em>, derived from the per-modality performance <em>s<sub>m</sub></em> and its absolute derivative <em>d<sub>m</sub></em>.
            Modalities with strong and stable performance are masked more frequently to mitigate modality imbalance.
          </p>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- Main contributions -->
<section class="section hero is-light">
  <div class="container is-max-desktop">
    <div class="columns is-centered has-text-centered">
      <div class="column is-four-fifths">
        <h2 class="title is-3">Main contributions ✨</h2>

        <div class="content has-text-justified">
          <ul>
            <li><strong>Dynamic, imbalance-aware masking (MIAM)</strong> that mitigates modality imbalance, promotes complementary multimodal learning, and improves robustness to missing data in ecological applications ⚖️ </li>
            <li><strong>Consistent improvements on ecological multimodal benchmarks</strong> (GeoPlant and TaxaBench), especially for under-optimized modalities, with an average gain of 2.3 AUC points over the next-best masking strategy on GeoPlant 📊 </li>
            <li><strong>Fine-grained interpretability</strong> across and within modalities (variables, time segments, image patches) 🔎 </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- Introduction -->
<section class="section">
  <div class="container is-max-desktop">
    <div class="columns is-centered has-text-centered">
      <div class="column is-four-fifths">
        <h2 class="title is-3">Introduction</h2>

        <div class="content has-text-justified">
          <p>
            Ecological modeling underpins conservation, climate adaptation, and environmental management.
            Modern ecological datasets are inherently <strong>multimodal</strong>, integrating heterogeneous signals such as environmental tabular variables 📊, climate time series 📈, bioacoustics 🔊, natural images 📷, and satellite imagery 🛰️.
          </p>

          <p>
            Learning and inference in this setting are challenging because:
          </p>

          <ul>
            <li><strong>inputs are often incomplete</strong>, with missing data occurring either at the modality level (e.g., a satellite image hidden by clouds) or within modalities (e.g., gaps in a climate time series);</li>
            <li><strong>modalities contribute unequally</strong>, leading to modality imbalance during optimization;</li>
            <li><strong>interpretability is essential</strong>, both across modalities (is satellite imagery more useful than tabular data?) and within them (which year of a time series matters most?).</li>
          </ul>

        </div>

        <aside class="definition-box">
          <span class="definition-label">Definition · Modality imbalance</span>
          <p>
            <strong>Modality imbalance</strong> occurs when one or a few modalities capture most of the predictive signal early in training.
            The model then relies on them and under-optimizes the other, potentially complementary, modalities.
            As a result, a multimodal model evaluated on a weaker modality alone can perform much worse than a model trained on that modality only:
          </p>
          <div class="page-figure" style="margin: 1.25rem 0 0;">
            <img src="{{ '/assets/thesis/img/miam/figure_1.webp' | relative_url }}" alt="Validation AUC on GeoPlant when evaluated with satellite imagery only, for different masking strategies" loading="lazy" style="max-width: 480px; width: 100%;">
            <p class="figure-caption">
              <strong>Modality imbalance on GeoPlant.</strong>
              Evaluated with satellite imagery only, multimodal models trained with masking strategies that ignore modality imbalance fall well below a unimodal model, because the dominant modalities hinder the optimization of the satellite branch.
              MIAM closes most of this gap by masking the dominant modalities more often.
            </p>
          </div>
        </aside>

        <div class="content has-text-justified">
          <p>
            By exposing models to incomplete inputs during training, <strong>masking strategies</strong> provide a principled approach to improving robustness to missing data while enabling structured analysis of input contributions.
          </p>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- Unified view -->
<section class="section" style="padding-bottom: 0rem;">
  <div class="container is-max-desktop">
    <div class="columns is-centered has-text-centered">
      <div class="column is-four-fifths">
        <h2 class="title is-3">A Unified View of Masking Strategies</h2>

        <div class="content has-text-justified">
          <style>
            .token-term {
              text-decoration: underline dotted;
              text-underline-offset: 2px;
              cursor: help;
            }
            #token-definition-tooltip {
              position: fixed;
              z-index: 9999;
              max-width: 300px;
              padding: 0.55rem 0.7rem;
              border-radius: 8px;
              border: 1px solid #d8d8d8;
              background: #ffffff;
              color: #1a1a1a;
              font-size: 0.9rem;
              line-height: 1.35;
              box-shadow: 0 8px 22px rgba(0, 0, 0, 0.14);
              pointer-events: none;
              opacity: 0;
              transform: translateY(3px);
              transition: opacity 100ms ease, transform 100ms ease;
            }
            #token-definition-tooltip.is-visible {
              opacity: 1;
              transform: translateY(0);
            }
          </style>
          <div id="token-definition-tooltip" role="tooltip" aria-hidden="true"></div>
          <p>
            We formalize masking strategies as <strong>probability distributions over the unit hypercube</strong>,
            where each dimension corresponds to a modality.
            With <em>M</em> modalities, we define a masking probability vector p = (p<sub><em>1</em></sub>, ..., p<sub><em>M</em></sub>) ∈ [0,1]<sup><em>M</em></sup>, where p<sub><em>m</em></sub> denotes the probability of masking a <span class="token-term" data-token-definition="A token is the smallest input unit processed by the model (for example, one tabular variable, one time step, or one image patch).">token</span> of modality <em>m</em>.
            A masking strategy is then a probability distribution 𝒟 over [0,1]<sup><em>M</em></sup> from which p is sampled during training.
          </p>

          <p>
            This view makes the limitations of existing strategies visible.
            Most are fixed and only ever train on a few kinds of input subsets:
            with many tokens per modality, it becomes very unlikely that the model sees a single modality on its own.
            None of them, except OPM, react to modality imbalance, and OPM only masks whole modalities and never masks the weakest one.
          </p>

          <p>
            Existing approaches, and the variants leading to MIAM, can all be represented within this framework:
          </p>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section pt-0" style="padding-bottom: 0.5rem;">
  <div style="display: flex; justify-content: center; width: 100%;">
    <iframe id="hypercubes-frame"
            src="/assets/html/hypercubes.html"
            title="Masking strategies as distributions over the unit hypercube"
            loading="lazy"
            style="width: 100%; max-width: 900px; height: 1000px; border: none;"
            frameborder="0"
            scrolling="no">
    </iframe>
  </div>
</section>

<script>
(function () {
  const frame = document.getElementById('hypercubes-frame');
  if (!frame) return;

  function setFrameHeight(height) {
    const h = Number(height);
    if (!Number.isFinite(h) || h <= 0) return;
    frame.style.height = `${Math.ceil(h)}px`;
  }

  window.addEventListener('message', function (event) {
    if (!event.data || typeof event.data !== 'object') return;
    if (!frame.contentWindow || event.source !== frame.contentWindow) return;
    if (!Object.prototype.hasOwnProperty.call(event.data, 'iframeHeight')) return;
    setFrameHeight(event.data.iframeHeight);
  });
})();
</script>

<!-- MIAM -->
<section class="section" style="padding-bottom: 0rem;">
  <div class="container is-max-desktop">
    <div class="columns is-centered has-text-centered">
      <div class="column is-four-fifths">
        <h2 class="title is-3">MIAM 😋</h2>

        <div class="content has-text-justified">
          <p>
            <em>(“Miam” is French for “yum”.)</em>
            MIAM provides a principled alternative built on three key properties:
          </p>

          <ul>
            <li>
              <strong>Full support:</strong> Masking probabilities are sampled over the entire
              hypercube, allowing <em>any</em> combination of masked and unmasked tokens
              to occur during training.
            </li>

            <li>
              <strong>Corner prioritization:</strong> Rather than sampling uniformly, MIAM uses a
              <em>corner-anchored mixture of product beta distributions</em>. Each mixture component
              concentrates probability mass near one of the <em>2<sup>M</sup></em> hypercube corners,
              promoting training on informative subsets (e.g., single-modality or near-complete inputs).
            </li>

            <li>
              <strong>Imbalance awareness:</strong> MIAM dynamically adjusts the sharpness of these
              beta distributions based on each modality's validation performance <em>s<sub>m</sub></em>
              and how fast it changes, <em>d<sub>m</sub></em>. Modalities with
              high and stable unimodal performance are masked more frequently, encouraging
              the model to better optimize slower-learning or underutilized modalities.
            </li>
          </ul>
        </div>

        <div class="content has-text-justified">
          <p>
            The following interactive visualization illustrates how these principles translate into a dynamic masking distribution during training:
          </p>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section pt-0" style="padding-bottom: 3rem;">
  <div style="display: flex; justify-content: center; width: 100%;">
    <iframe id="miam-interactive-frame"
            src="/assets/html/miam_interactive.html"
            title="Interactive MIAM masking distribution"
            loading="lazy"
            style="width: 100%; max-width: 900px; height: 1100px; border: none;"
            frameborder="0"
            scrolling="no">
    </iframe>
  </div>
</section>

<script>
(function () {
  const frame = document.getElementById('miam-interactive-frame');
  if (!frame) return;

  function setFrameHeight(height) {
    const h = Number(height);
    if (!Number.isFinite(h) || h <= 0) return;
    frame.style.height = `${Math.ceil(h)}px`;
  }

  window.addEventListener('message', function (event) {
    if (!event.data || typeof event.data !== 'object') return;
    if (!frame.contentWindow || event.source !== frame.contentWindow) return;
    if (!Object.prototype.hasOwnProperty.call(event.data, 'iframeHeight')) return;
    setFrameHeight(event.data.iframeHeight);
  });
})();
</script>

<!-- Results -->
<section class="section hero is-light">
  <div class="container is-max-desktop">
    <div class="columns is-centered has-text-centered">
      <div class="column is-four-fifths">
        <h2 class="title is-3">Results</h2>

        <div class="content has-text-justified">
          <p>
            We compare MIAM with existing masking strategies on two ecological benchmarks:
          </p>
          <ul>
            <li>
              <a href="https://arxiv.org/abs/2408.13928" target="_blank"><strong>GeoPlant</strong></a>: species distribution modeling of 1,783 plant species across Europe from three modalities: tabular environmental variables, climate and Landsat time series, and Sentinel-2 satellite images (metric: AUC).
            </li>
            <li>
              <a href="https://arxiv.org/abs/2411.00683" target="_blank"><strong>TaxaBench</strong></a>: species classification of 199 species from iNaturalist observations with five modalities: ground-level image, audio, geographic location, environmental variables, and satellite image (metric: top-1 accuracy).
            </li>
          </ul>
          <p>
            For each strategy, a <em>single</em> trained model is evaluated on many input subsets, without retraining.
            As an upper bound, the <em>oracle</em> is a separate model trained directly on each subset, which is impractical in general since the number of subsets grows exponentially.
          </p>
        </div>

        <div class="table-container">
          <table class="table is-narrow results-table">
            <thead>
              <tr><th>Masking strategy</th><th>GeoPlant<br>(avg. AUC)</th><th>TaxaBench<br>(avg. top-1 acc.)</th></tr>
            </thead>
            <tbody>
              <tr><td>Constant</td><td>80.4</td><td>—</td></tr>
              <tr><td>Uniform</td><td>83.2</td><td>37.7</td></tr>
              <tr><td>Dirichlet</td><td>80.6</td><td>37.4</td></tr>
              <tr><td>Modality dropout</td><td>81.5</td><td>35.9</td></tr>
              <tr><td>OPM</td><td>83.8</td><td>31.2</td></tr>
              <tr class="is-ours"><td><strong>MIAM (ours)</strong></td><td><strong>86.1</strong></td><td><strong>38.7</strong></td></tr>
              <tr class="is-oracle"><td>Oracle (one model per subset)</td><td>87.2</td><td>40.0</td></tr>
            </tbody>
          </table>
        </div>
        <p class="table-note has-text-centered">
          Average over 12 input subsets per dataset, on the test sets.
          On TaxaBench, each modality is a single token, so constant masking is equivalent to modality dropout.
          Per-subset results are in the paper.
        </p>


        <div class="content has-text-justified" style="margin-top: 2rem;">
          <p>
            <strong>MIAM is strong on every input subset</strong>, with the largest gains where modality imbalance hurts most (e.g., satellite imagery or single variables alone), and stays close to the oracle, even though a single model is trained instead of one per subset.
          </p>
        </div>

        <div class="page-figure">
          <img src="{{ '/assets/thesis/img/miam/figure_4.svg' | relative_url }}" alt="Ablation study: validation AUC per modality for uniform masking, uniform hypercube, beta hypercube and MIAM, and evolution of the imbalance coefficients during training" loading="lazy">
          <p class="figure-caption has-text-justified">
            <strong>Each design principle helps.</strong>
            Validation AUC on GeoPlant for uniform masking and the successive variants leading to MIAM: uniform hypercube (full support), beta hypercube (corner prioritization), and MIAM (imbalance awareness) (left).
            Performance is similar for the dominant time-series modality, while each added principle improves the other modalities, most notably satellite imagery.
            The cyclic patterns of MIAM follow the relative learning speed <em>ρ<sub>d</sub></em>, which periodically shifts the training focus across modalities (right).
          </p>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- Ecological insights -->
<section class="section">
  <div class="container is-max-desktop">
    <div class="columns is-centered has-text-centered">
      <div class="column is-four-fifths">
        <h2 class="title is-3">Ecological Insights</h2>

        <div class="content has-text-justified">
          <p>
            Because a MIAM-trained model works reliably on any subset of tokens, comparing its performance across subsets reveals which inputs drive the predictions, both across and within modalities.
            On GeoPlant, this highlights two well-known ecological signals:
          </p>
          <ul>
            <li>
              <strong>Red and NIR bands.</strong> Performance consistently improves when the red and near-infrared bands of the satellite image are used together. These are the bands used to compute the NDVI vegetation index, which captures biomass and vegetation phenology.
            </li>
            <li>
              <strong>Extreme events.</strong> Performance generally improves with longer climate time series, with a marked jump once the series includes the 2003 European heatwave.
            </li>
          </ul>
        </div>

        <div class="image-grid cols-2" style="margin: 2rem 0 1rem;">
          <div class="grid-item">
            <img src="{{ '/assets/thesis/img/miam/figure_5a.svg' | relative_url }}" alt="Performance across combinations of satellite spectral bands" loading="lazy" style="box-shadow: none;">
            <p class="caption figure-caption">(a) Performance across spectral band combinations of the satellite image.</p>
          </div>
          <div class="grid-item">
            <img src="{{ '/assets/thesis/img/miam/figure_5b.svg' | relative_url }}" alt="Performance with increasing historical climatic context" loading="lazy" style="box-shadow: none;">
            <p class="caption figure-caption">(b) Performance with increasing historical climatic context.</p>
          </div>
        </div>

        <div class="content has-text-justified">
          <p>
            Such analyses rely on inspecting selected subsets by hand. A natural next step is to compute token-level Shapley values, giving a single contribution score per token, as we did for tabular data in <a href="{{ '/publications/masksdm/' | relative_url }}">MaskSDM</a>.
          </p>

          <p><strong>
            For full methodological details and experimental results, read the
            <a href="https://openreview.net/forum?id=oljjAkgZN4" target="_blank">paper 📄</a></strong>
          </p>
          <p>
            Code: <a href="https://github.com/zbirobin/MIAM" target="_blank">github.com/zbirobin/MIAM</a> ·
            Trained models: <a href="https://huggingface.co/zbirobin/MIAM" target="_blank">huggingface.co/zbirobin/MIAM</a>
          </p>
        </div>
      </div>
    </div>
  </div>
</section>
<!-- End paper overview -->

<!-- Citation section -->

<!--BibTex citation -->
  <section class="section" id="BibTeX">
    <div class="container is-max-desktop content">
      <div class="bibtex-header">
        <h2 class="title">Citation</h2>
        <button class="copy-bibtex-btn" onclick="copyBibTeX()" title="Copy BibTeX to clipboard">
          <i class="fas fa-copy"></i>
          <span class="copy-text">Copy</span>
        </button>
      </div>
      <pre id="bibtex-code"><code>@inproceedings{
    zbinden2026miam,
    title={MIAM: Modality Imbalance-Aware Masking for Multimodal Ecological Applications},
    author={Robin Zbinden and Wesley Monteith-Finas and Gencer Sumbul and Nina van Tiel and Chiara Vanalli and Devis Tuia},
    booktitle={International Conference on Learning Representations (ICLR)},
    year={2026},
    url={https://openreview.net/forum?id=oljjAkgZN4}
}</code></pre>
    </div>
</section>
<!--End BibTex citation -->

<section class="section" style="padding-top: 0;">
  <div class="container is-max-desktop content">
    <h2 class="title is-5">Acknowledgments</h2>
    <p style="font-size: 0.95rem; color: var(--text-secondary);">
      This work was supported by the Swiss National Science Foundation under grant 200021_204057 “Learning unbiased habitat suitability at scale with AI (deepHSM)”, and by the Horizon Europe grant 101213369 (DVPS).
      We thank Julie Charlet for her early contributions to the time series component and Emanuele Dalsasso for his precious feedback.
    </p>
  </div>
</section>

  <footer class="footer">
  <div class="container">
    <div class="columns is-centered">
      <div class="column is-8">
        <div class="content">

          <p style="font-size: 0.8rem;">
            This page was built using the <a href="https://github.com/eliahuhorwitz/Academic-project-page-template" target="_blank">Academic Project Page Template</a> which was adopted from the <a href="https://nerfies.github.io" target="_blank">Nerfies</a> project page. This website is licensed under a <a rel="license"  href="http://creativecommons.org/licenses/by-sa/4.0/" target="_blank">Creative
            Commons Attribution-ShareAlike 4.0 International License</a>.
          </p>

        </div>
      </div>
    </div>
  </div>
</footer>

<!-- Statcounter tracking code -->
  
<!-- You can add a tracker to track page visits by creating an account at statcounter.com -->

<!-- End of Statcounter Code -->

<script>
(function () {
  const tokenDefinitionTooltip = document.getElementById('token-definition-tooltip');
  if (!tokenDefinitionTooltip) return;

  const OFFSET_X = 14;
  const OFFSET_Y = 14;

  function placeTooltip(event) {
    const x = event.clientX + OFFSET_X;
    const y = event.clientY + OFFSET_Y;
    const pad = 10;
    const maxX = window.innerWidth - tokenDefinitionTooltip.offsetWidth - pad;
    const maxY = window.innerHeight - tokenDefinitionTooltip.offsetHeight - pad;
    tokenDefinitionTooltip.style.left = `${Math.max(pad, Math.min(x, maxX))}px`;
    tokenDefinitionTooltip.style.top = `${Math.max(pad, Math.min(y, maxY))}px`;
  }

  let openTerm = null;

  function show(el, event) {
    const definition = el.getAttribute('data-token-definition');
    if (!definition) return;
    tokenDefinitionTooltip.textContent = definition;
    tokenDefinitionTooltip.classList.add('is-visible');
    tokenDefinitionTooltip.setAttribute('aria-hidden', 'false');
    openTerm = el;
    if (event && event.clientX !== undefined && (event.clientX || event.clientY)) {
      placeTooltip(event);
    } else {
      // tap / keyboard: anchor below the term
      const r = el.getBoundingClientRect();
      placeTooltip({ clientX: r.left, clientY: r.bottom - OFFSET_Y + 6 });
    }
  }

  function hide() {
    tokenDefinitionTooltip.classList.remove('is-visible');
    tokenDefinitionTooltip.setAttribute('aria-hidden', 'true');
    openTerm = null;
  }

  const hasHover = window.matchMedia('(hover: hover)').matches;

  document.querySelectorAll('.token-term').forEach((el) => {
    el.setAttribute('tabindex', '0');
    el.setAttribute('role', 'button');
    el.setAttribute('aria-describedby', 'token-definition-tooltip');

    if (hasHover) {
      el.addEventListener('mouseenter', (event) => show(el, event));
      el.addEventListener('mousemove', placeTooltip);
      el.addEventListener('mouseleave', hide);
    }

    // tap (touch screens) toggles the definition
    el.addEventListener('click', (event) => {
      event.stopPropagation();
      const r = el.getBoundingClientRect();
      show(el, { clientX: r.left, clientY: r.bottom - OFFSET_Y + 6 });
    });

    el.addEventListener('focus', () => show(el));
    el.addEventListener('blur', hide);
  });

  document.addEventListener('click', () => { if (openTerm) hide(); });
  window.addEventListener('scroll', () => { if (openTerm && !hasHover) hide(); }, { passive: true });
})();
</script>