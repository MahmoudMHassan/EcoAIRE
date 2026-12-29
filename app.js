// A single selection drives the comparison, figures and interpretation.
const studies = collection.studies;
const selected = new Map(studies.map(study => [study.id, study.tests[0]]));
const dimensions = {
  H: { title: "Hypothesis", hint: "What is predicted?" },
  O: { title: "Operationalization", hint: "How is it measured?" },
  C: { title: "Context", hint: "Under what conditions?" },
  E: { title: "Evidence", hint: "What did they find?" }
};
const view = document.querySelector("#view");
const tabs = [...document.querySelectorAll('[role="tab"]')];
const panel = document.querySelector("#panel");
const panelContent = document.querySelector("#panel-content");
const showSources = document.querySelector("#show-sources");
let currentView = "comparison";
let mobileDimension = "H";
let linearGraph = false;

const icons = {
  flask: "<path d='M9 3h6M10 3v6L4.4 18.1Q3 21 6.3 21h11.4q3.3 0 1.9-2.9L14 9V3M7 14c4-2 6 2 10 0'/>",
  book: "<path d='M12 6C9 4 5 4 2.5 5v14c3-1 6-1 9.5 1 3.5-2 6.5-2 9.5-1V5C19 4 15 4 12 6Zm0 0v14'/>",
  download: "<path d='M12 3v12m-5-5 5 5 5-5M4 15v4a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-4'/>",
  waves: "<path d='M2 6c4 4 6-4 10 0s6-4 10 0M2 12c4 4 6-4 10 0s6-4 10 0M2 18c4 4 6-4 10 0s6-4 10 0'/>",
  papers: "<path d='M9 3h7l4 4v11H9a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM15 3v5h5M4 7v13a1 1 0 0 0 1 1h11M11 11h6m-6 3h5'/>",
  external: "<path d='M6 18 18 6M6.5 6H18v11.5'/>",
  graph: "<rect x='9' y='3' width='6' height='5' rx='1'/><path d='M12 8v4m-7 4v-4h14v4M12 12v4'/><circle cx='5' cy='18' r='2'/><circle cx='12' cy='18' r='2'/><circle cx='19' cy='18' r='2'/>",
  matrix: "<rect x='3' y='4' width='18' height='16' rx='2'/><path d='M3 9h18M9 9v11m6-11v11'/>",
  bars: "<path d='M3 3v16a2 2 0 0 0 2 2h16M8 16v-5m5 5V5m5 11V8'/>",
  split: "<path d='M3 12h3c6 0 5-7 11-7h4m-3-3 3 3-3 3M6 12c6 0 5 7 11 7h4m-3-3 3 3-3 3'/>",
  close: "<path d='m6 6 12 12M6 18 18 6'/>",
  down: "<path d='m6 9 6 6 6-6'/>",
  next: "<path d='M4 12h15m-6-6 6 6-6 6'/>",
  info: "<circle cx='12' cy='12' r='9'/><path d='M12 11v5m0-9v.3'/>",
  supports: "<circle cx='12' cy='12' r='9'/><path d='m8 12 3 3 5-6'/>",
  neutral: "<circle cx='12' cy='12' r='9'/><path d='M8 12h8'/>",
  contradicts: "<circle cx='12' cy='12' r='9'/><path d='m9 9 6 6m-6 0 6-6'/>",
};

function icon(name) {
  return `<svg class="icon" aria-hidden="true" viewBox="0 0 24 24">${icons[name]}</svg>`;
}

function outside(url, label, className = "") {
  return `<a class="${className}" href="${url}" target="_blank" rel="noopener noreferrer">${label}${icon("external")}</a>`;
}

function artwork(study) {
  return `<span aria-hidden="true" class="art ${study.id}"></span>`;
}

function cite(study) {
  return `${study.short} (${study.year})`;
}

function sourceLink(study, key, withNote = false) {
  const source = study.sources[key];
  const label = `${source.label} · ${source.where}${withNote ? " · PDF p. " + source.page : ""}`;
  const link = outside(`${study.pdf}#page=${source.page}`, label, "citation");
  return withNote ? `<li>${link}<p>${source.note}</p></li>` : link;
}

function letter(key) {
  return `<span class="letter field-${key}">${key}</span>`;
}

function verdict(test) {
  const value = test.E.verdict;
  const kind = value.toLowerCase();
  return `<span class="verdict ${kind}">${icon(kind)}${value}</span>`;
}

// Short readings for the overview. The detailed limitations and verdicts
// remain in the reviewed records used by the download and frozen pilot.
const verdictContext = {
  lakes: {
    scope: "Inconclusive in invaded lakes",
    limit: "All 63 lakes already had invaders. First establishment was unmeasured."
  },
  plots: {
    scope: "Mixed across lakes",
    limit: "16 lakes showed a negative association, 7 a positive one and 37 no clear trend."
  },
  density: {
    scope: "Partial evidence for density",
    limit: "The other three results were inconclusive. Density alone cannot isolate a richness effect."
  },
  growth: {
    scope: "Growth in this experiment",
    limit: "Species identity varied with richness. Establishment was unmeasured."
  },
  survey: {
    scope: "Catch association",
    limit: "Catch estimates biomass indirectly. Researchers surveyed the same five sites repeatedly."
  },
  basins: {
    scope: "Inconclusive across basins",
    limit: "Basin counts cannot show whether native fish prevented individual introductions."
  }
};

function finding(test, statistic = "") {
  const {scope, limit} = verdictContext[test.id];
  return `<span class="finding">
    <span class="verdict-line">${verdict(test)}<span class="verdict-scope">${scope}</span></span>
    <span>${test.E.text}</span>
    ${statistic}
    <span class="verdict-limit">${limit}</span>
  </span>`;
}

function studyHeader(study) {
  const test = selected.get(study.id);
  const options = study.tests.map(item =>
    `<option value="${item.id}" ${item === test ? "selected" : ""}>${item.name}</option>`
  ).join("");
  const testChoice = study.tests.length === 1
    ? `<span class="fixed-test">${test.name} <small class="test-count">1 of 1</small></span>`
    : `<label class="test-choice">${test.name} <small class="test-count">${study.tests.indexOf(test) + 1} of ${study.tests.length}</small>${icon("down")}
         <select aria-label="Test for ${cite(study)}" data-study="${study.id}">${options}</select>
       </label>`;
  return `<div class="study-heading">
    ${artwork(study)}
    <div>
      <button class="byline" data-paper="${study.id}" aria-label="Publication details for ${cite(study)}">
        ${study.short} <span>(${study.year})</span>${icon("external")}
      </button>
      ${testChoice}
    </div>
  </div>`;
}

function measures(test) {
  return `<span class="measures">
    <span><b>Predictor</b>${test.O.predictor}</span>
    <span><b>Outcome</b>${test.O.outcome}</span>
  </span>`;
}

function cellContent(test, key) {
  switch (key) {
    case "H": return test.H.text;
    case "O": return measures(test);
    case "C": return `<span class="design">${test.C.design}</span>${test.C.text}`;
    case "E": return `${finding(test)}
      <span class="text-action">View evidence ${icon("next")}</span>`;
  }
}

function inlineSources(study, key) {
  if (!showSources.checked) return "";
  const refs = selected.get(study.id)[key].refs;
  return `<div class="inline-sources">${refs.map(ref => sourceLink(study, ref)).join("")}</div>`;
}

function comparisonCell(study, key) {
  const test = selected.get(study.id);
  return `<td>
    <div class="small-header">${studyHeader(study)}</div>
    <button class="cell cell-${key}" data-detail="${study.id}" data-key="${key}">
      <span class="visually-hidden">${cite(study)}, ${dimensions[key].title}. </span>
      ${cellContent(test, key)}
    </button>
    ${inlineSources(study, key)}
  </td>`;
}

function compareDimension(key) {
  const field = dimensions[key];
  openPanel(field.title, `<section class="dimension-studies">
    <h3>${field.hint}</h3>
    <p>Choose a study to inspect the selected test and its sources.</p>
    ${studies.map(study => {
      const test = selected.get(study.id);
      return `<button data-detail="${study.id}" data-key="${key}">
        <span class="text-action">${cite(study)} · ${test.name} ${icon("next")}</span>
        ${key === "E" ? finding(test) : cellContent(test, key)}
      </button>`;
    }).join("")}
  </section>`);
}

function comparison() {
  const rows = Object.entries(dimensions).map(([key, field]) => `
    <tr class="${key === mobileDimension ? "current-row" : ""}">
      <th scope="row">
        <button class="row-title" data-dimension="${key}" aria-haspopup="dialog" aria-controls="panel">
          ${letter(key)}<span class="row-copy">${field.title}<span>${field.hint}</span></span>
        </button>
      </th>
      ${studies.map(study => comparisonCell(study, key)).join("")}
    </tr>`).join("");
  return `<div class="matrix-box">
    <table class="matrix">
      <caption class="visually-hidden">Three freshwater studies of biotic resistance. Select a cell to inspect the source.</caption>
      <thead><tr>
        <th scope="col"><button class="guide" data-open="methods">Framework ${icon("info")}</button></th>
        ${studies.map(study => `<th scope="col">${studyHeader(study)}</th>`).join("")}
      </tr></thead>
      <tbody>${rows}</tbody>
    </table>
  </div>
  <div class="takeaway">
    ${icon("split")}<div><h2>Why results differ</h2><p>${takeaway()}</p></div>
    <button class="text-action" data-view="differences">Key differences ${icon("next")}</button>
  </div>`;
}

function takeaway() {
  const gu = selected.get("gu");
  const capers = selected.get("capers");
  const outcome = gu.id === "growth" ? "how fast tilapia grow" : "how much tilapia the fishery catches";
  const plantResult = {
    lakes: "Capers counts invaders in lakes that already contain them.",
    plots: "Capers compares neighboring plant communities within lakes.",
    density: "Capers examines vegetation density, which can be high even in a single-species stand."
  };
  return `${plantResult[capers.id]} Gu tests ${outcome}, while Leprieur counts established species across river basins. An invader can perform poorly and still establish.`;
}

function plotView() {
  const figures = studies.map(study => {
    const test = selected.get(study.id);
    return `<article id="plot-${study.id}" tabindex="-1" aria-label="${cite(study)} · ${test.name}">
      ${studyHeader(study)}
      <div class="plot-body">
        ${evidencePlot(test.E.plot)}
        ${finding(test)}
        <button class="text-action" data-detail="${study.id}" data-key="E">View evidence ${icon("next")}</button>
        ${inlineSources(study, "E")}
      </div>
    </article>`;
  }).join("");
  return `<div class="plots-grid">${figures}</div>
    <p class="reading-note">${icon("info")} Each plot uses its study’s measure. Correlations, growth ratios and explained variation have different meanings. Compare the direction and context of each finding.</p>`;
}

function catchShare(other) {
  const total = 10 + other;
  const percent = 100 * 10 / total;
  return `10 kg ÷ ${total} kg = <strong>${Number(percent.toFixed(1))}%</strong> of the catch`;
}

function catchExample(growth) {
  return `<div class="catch-example">
    <strong>Keep tilapia catch fixed at 10 kg</strong>
    <p>These are illustrative weights. Move the slider to change only the catch of other fish.</p>
    <label for="other-fish">Other fish <b id="other-mass">10 kg</b></label>
    <input type="range" id="other-fish" min="0" max="90" step="5" value="10" aria-valuetext="10 kg">
    <output for="other-fish">${catchShare(10)}</output>
    <button class="text-action" data-catch-action>${growth ? "Switch Gu to River survey" : "See both survey regressions"} ${icon("next")}</button>
  </div>`;
}

view.addEventListener("input", event => {
  if (event.target.id !== "other-fish") return;
  const mass = event.target.valueAsNumber;
  event.target.setAttribute("aria-valuetext", mass + " kg");
  view.querySelector("#other-mass").textContent = mass + " kg";
  view.querySelector(".catch-example output").innerHTML = catchShare(mass);
});

// These are alternative readings of the hypothesis, separate from the
// reviewed test-level verdicts. The comparison always covers all six tests.
const definitions = {
  growth: {
    label: "Growth",
    question: "Do invaders grow less with more native species?",
    summary: "Tilapia grew less over two weeks. Species identity also varied, so the effect of richness alone remains uncertain."
  },
  establishment: {
    label: "Establishment",
    question: "Are introduced species less likely to establish in richer communities?",
    summary: "No study followed individual introductions. Leprieur counted established species, but the number introduced could differ among basins."
  },
  coexistence: {
    label: "Coexistence",
    question: "Do native-rich lakes or patches contain fewer invasive plant species?",
    summary: "Capers found no clear lake-wide relationship and mixed patterns within lakes. These snapshots describe co-occurrence, leaving long-term persistence unresolved."
  }
};
let definition = "growth";

// Each tuple gives the applicable definition, the endpoint match and the
// reason. A related endpoint never inherits a verdict for the new question.
const endpoints = {
  lakes: ["coexistence", "Direct", "Species counts in already invaded lakes"],
  plots: ["coexistence", "Direct", "Species counts in patches within lakes"],
  density: [null, null, "Plant density replaces richness as the predictor."],
  growth: ["growth", "Direct", "Change in tilapia mass after stocking"],
  survey: [null, null, "Catch estimates standing biomass. Individual growth is unknown."],
  basins: ["establishment", "Indirect", "Established species per basin. Introductions were not counted."]
};

function definitionResults(expanded = false) {
  const {question, summary} = definitions[definition];
  const relevant = [], excluded = [];
  for (const study of studies) for (const test of study.tests) {
    const [target, match, reason] = endpoints[test.id];
    const fit = target === definition ? match : "Outside scope";
    const group = target === definition ? relevant : excluded;
    group.push(`<li data-fit="${fit}">
      <button class="text-action" data-inspect="${test.id}">${study.short} · ${test.name} ${icon("next")}</button>
      <span>${reason}</span>
      <strong>${fit}${fit === "Direct" ? " · " + test.E.verdict : ""}</strong>
    </li>`);
  }
  return `<div class="definition-reading"><h3>${question}</h3><p>${summary}</p>
      <ul class="endpoint-list">${relevant.join("")}</ul>
    </div>
    <details class="excluded" ${expanded ? "open" : ""}>
      <summary>Outside scope · ${excluded.length} of ${excluded.length + relevant.length} tests</summary>
      <ul class="endpoint-list">${excluded.join("")}</ul>
    </details>`;
}

function sensitivity() {
  return `<section class="sensitivity" aria-labelledby="definition-title">
    <div class="definition-header">
      <h2 id="definition-title">What counts as resistance?</h2>
      <div class="definition-options" role="radiogroup" aria-labelledby="definition-title">
        ${Object.entries(definitions).map(([id, item]) => `<label>
          <input type="radio" name="definition" value="${id}" ${definition === id ? "checked" : ""}>
          <span>${item.label}</span></label>`).join("")}
      </div>
    </div>
    <div id="definition-results">${definitionResults()}</div>
    <details><summary>How we assess relevance</summary>
      <p>These are our working definitions. A <b>direct</b> match measures richness and the specified outcome at the stated scale. Only these rows show the original verdict. Directness describes fit, independent of causal strength.</p>
      <p>An <b>indirect</b> match uses a proxy for the outcome. We treat basin inventories as a proxy for establishment because the study explicitly counted established species. Basin membership alone cannot establish local coexistence.</p>
      <p><b>Outside scope</b> means the predictor or outcome answers a different question. A neutral finding still addresses its original question. Tests from the same paper can share observations, so we never tally votes.</p>
    </details>
  </section>`;
}

const differenceRules = {
  Meaning: "Does the predictor, invasion stage or outcome change the biological prediction?",
  Measurement: "For the same question, does the measure, unit, proxy or denominator change?",
  Context: "Does the population, scale, setting or design change what we can infer?"
};

function classificationGuide() {
  return `<div class="classification">
    <h2>How we classify differences</h2>
    <p>Check each question in order. A comparison can have more than one label.</p>
    <div class="rule-grid">${Object.entries(differenceRules).map(([label, rule]) =>
      `<div><strong class="rule" data-rule="${label}">${label}</strong><p>${rule}</p></div>`).join("")}</div>
  </div>`;
}

function differenceView() {
  const plant = selected.get("capers").id;
  const growth = selected.get("gu").id === "growth";
  const plantScale = {
    lakes: "Capers compares whole lakes where invaders already occur. The analysis asks how many invasive species coexist there.",
    plots: "Capers compares small plots within each lake. A local pattern can disappear when all plots are combined into a lake inventory.",
    density: "Capers scores the most abundant native plant in each plot. A single dominant species can give a plot a high density score even if few species are present."
  };
  const rows = [
    {
      labels: ["Measurement"],
      title: growth ? "Gu’s separate river survey" : "Two measures of tilapia catch",
      intro: growth
        ? "The experiment measured growth. This example explores catch from Gu’s field surveys."
        : "The survey uses two measures of catch to estimate biomass.",
      text: "Gu analysed the same 16 surveys twice, using the log of tilapia’s share of total catch mass in Figure 4 and kilograms of tilapia in Figure 5. Only the share depends on the rest of the catch.",
      example: catchExample(growth),
      links: [["gu", "ratio"], ["gu", "mass"]]
    },
    {
      labels: ["Meaning", "Context"],
      title: "From patches to river basins",
      intro: "The spatial scale changes alongside the shift from local occurrence or inventories to established species.",
      text: `${plantScale[plant]} Leprieur counts established non-native fish species across river basins. ${plant === "density" ? "This changes both the predictor, from plant density to fish richness, and the scale." : "Both tests count species, but changing the area changes the comparison."} Two species can share a basin without ever competing in the same patch.`,
      links: [["capers", selected.get("capers").E.refs[0]], ["leprieur", "databases"], ["leprieur", "model"]]
    },
    {
      labels: ["Meaning"],
      title: "Establishment and performance",
      intro: "The studies ask different biological questions.",
      text: growth
        ? "Gu placed tilapia in every treatment. A reduction in growth tells us how an invader performs once present. Leprieur asks how many non-native fish species establish. Slower growth can coexist with successful establishment, so the two findings can both be true."
        : "Gu samples fish populations already present. A smaller catch can indicate lower biomass even though the population persists. Leprieur counts established species, so a change in biomass alone could leave the basin’s count unchanged.",
      links: [["gu", "focus"], ["gu", growth ? "experiment" : "catch"], ["leprieur", "table"]]
    },
    {
      labels: ["Context"],
      title: "What can the design establish?",
      intro: growth ? "A manipulated treatment narrows the causal question." : "All three selected tests are observational.",
      text: growth
        ? "Gu varied fish assemblages and measured growth after two weeks. This supports a response to those treatments. Richness and species identity varied together, limiting attribution to richness alone. The field studies describe associations, even after statistical adjustment."
        : "Fish catches and species inventories record communities as found. Habitat, sampling and opportunities for introduction can affect both native diversity and invader abundance. Leprieur adjusts for six factors, but that cannot reproduce an intervention. Switch Gu to the growth experiment to see what changes.",
      links: [["capers", "analysis"], ["gu", growth ? "growth" : "sites"], ["leprieur", "model"]]
    }
  ];
  return `${sensitivity()}${classificationGuide()}
    <div class="difference-heads">${studies.map(studyHeader).join("")}</div>
    <div class="insights">${rows.map(row => `<article>
      <div><div class="rule-labels">${row.labels.map(label => `<span class="rule" data-rule="${label}">${label}</span>`).join("")}</div><h2>${row.title}</h2><p>${row.intro}</p></div>
      <div><p>${row.text}</p>${row.example || ""}
      <div class="evidence-links">${row.links.map(([id, ref]) => {
        const study = studies.find(item => item.id === id);
        const source = study.sources[ref];
        return outside(`${study.pdf}#page=${source.page}`, `${study.short} · ${source.label} · ${source.where}`, "citation");
      }).join("")}</div></div>
    </article>`).join("")}</div>`;
}

// The visual tree and linear reading view share records, controls and citations.
// Connecting lines show the order of interpretation, never a causal estimate.
function graphStatistic(plot) {
  if (plot.type === "correlation") {
    return `${plot.label} = ${String(plot.value).replace("-", "−")} · p = ${plot.p}`;
  }
  if (plot.type === "growth") return `Growth regression · R² = ${plot.regression.r2} · p ${plot.regression.p}`;
  if (plot.type === "regressions") return plot.values.map(v => `${v.label} R² = ${v.value}`).join(" · ");
  const total = plot.values.reduce((sum, item) => sum + item.value, 0);
  return `${plot.values[0].label} · ${plot.values[0].value} of ${total} ${plot.unit}`;
}

function graphBranch(study) {
  const test = selected.get(study.id);
  const {H, O, C, E} = test;
  const treatment = C.design === "Experimental";
  const steps = [
    ["H", "Prediction", H.text],
    ["C", treatment ? "Manipulated treatment" : "Observed association", C.text],
    ["O", "Measurements", measures(test)],
    ["E", H.stage, finding(test, `<span class="graph-stat">${graphStatistic(E.plot)}</span>`)]
  ];
  return `<article class="branch ${treatment ? "manipulated" : "observed"}" aria-label="${cite(study)} · ${test.name}">
    ${studyHeader(study)}
    <ol>${steps.map(([field, label, content]) => `<li>
      <button class="graph-node" data-detail="${study.id}" data-key="${field}">
        <span class="visually-hidden">${cite(study)} · ${dimensions[field].title}. </span>
        <span class="node-label">${label} ${icon("next")}</span>
        ${content}
      </button>
      ${inlineSources(study, field)}
    </li>`).join("")}</ol>
  </article>`;
}

function graphView() {
  const growth = selected.get("gu").id === "growth";
  const proposal = studies.find(study => study.id === "capers");
  const contrast = growth
    ? "Gu measured growth after tilapia were already present. Slower growth can occur even if a species establishes. Leprieur counted established species, so the two results can coexist."
    : "Gu measured how much tilapia the fishery caught. A smaller catch can leave the number of established species unchanged. Leprieur counted those species across basins.";
  const capers = {
    lakes: "Capers also counted species, but only in lakes that already had invaders.",
    plots: "Capers measured local coexistence within each lake. Basin counts can hide differences among patches.",
    density: "Capers measured vegetation density. A stand of one species can be dense, so this branch tests richness only indirectly."
  };
  return `<section class="hypothesis-graph" aria-label="Hypothesis graph">
    <div class="graph-tools">
      <p>Follow each prediction to its evidence. Select a step to inspect its sources.</p>
      <div class="graph-actions">
        <button class="text-action" id="graph-layout" aria-pressed="${linearGraph}" aria-controls="graph-paths">Text view</button>
        <button class="text-action" id="download-graph" title="Download the knowledge graph for all six tests">${icon("download")} JSON-LD · 6 tests</button>
      </div>
    </div>
    <div id="graph-paths" class="${linearGraph ? "linear" : "tree"}">
      <div class="graph-root">
        <div><h2>${collection.hypothesis}</h2><p>${collection.canonical}</p>
          ${outside(collection.network,"Hi Knowledge","citation")}</div>
        <div><h3>Proposed mechanism</h3><p>${proposal.sources.prediction.note} The selected tests cannot isolate competition.</p>
          ${outside(proposal.pdf+"#page="+proposal.sources.prediction.page, "Capers et al. · "+proposal.sources.prediction.where, "citation")}</div>
      </div>
      <div class="graph-branches">${studies.map(graphBranch).join("")}</div>
    </div>
    <div class="takeaway graph-insight">${icon("split")}<div>
      <h2>Why can the findings coexist?</h2><p>${contrast} ${capers[selected.get("capers").id]}</p>
      <button class="text-action" data-view="differences">Try three definitions of resistance ${icon("next")}</button>
      <div class="evidence-links">${studies.map(study =>
        `<button class="text-action" data-detail="${study.id}" data-key="E">${study.short} evidence ${icon("next")}</button>`
      ).join("")}</div>
    </div></div>
  </section>`;
}

// Alternative reading routes only. The reviewed PDF remains the cited edition.
const alternatives = {
  capers: ["https://pubmed.ncbi.nlm.nih.gov/18229847/", "PubMed abstract"],
  gu: ["https://agris.fao.org/search/en/providers/122436/records/67599e1bc7a957febdfe9068", "FAO AGRIS abstract"],
  leprieur: ["https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.0060028", "PLOS full text (HTML)"]
};

function alternateLink(study) {
  const [url, label] = alternatives[study.id];
  return outside(url, label, "citation alternate");
}

function reference(study) {
  return `<article class="publication">
    <div class="study-heading">${artwork(study)}<strong>${cite(study)}</strong></div>
    <h3>${study.title}</h3>
    <p>${study.authors}. ${study.journal}.</p>
    <div class="evidence-links">
      ${outside(study.pdf, "Full text (PDF)", "citation")}
      ${outside("https://doi.org/" + study.doi, study.doi, "citation")}
      ${alternateLink(study)}
    </div>
  </article>`;
}

function workbookNote(study) {
  const { row, stance, predictor, outcome } = study.expert;
  return `<section class="panel-section">
    <h3>How the paper was classified</h3>
    <p>${study.conclusion} ${sourceLink(study, study.conclusionSource)}</p>
    <p>Hi Knowledge recorded <strong>${stance}</strong> for “${predictor.toLowerCase()}” and “${outcome.toLowerCase()}”. Our judgment applies to the selected test. The workbook row can describe a different outcome.</p>
    ${outside(collection.workbook, `Expert workbook · ${collection.sheet}, row ${row}`, "citation")}
  </section>`;
}

function comparisonCheck(study, test) {
  if (!study.comparisons || test.id === "density") return "";
  const capers = study.id === "capers";
  const within = test.id === "plots";
  const label = capers ? "How does the sample change the result?" : "Which Table 1 row tests resistance?";
  const initial = test.id === "lakes" ? study.comparisons.findIndex(row => row.n === test.E.plot.n) : 0;
  const options = study.comparisons.map((row, i) =>
    `<option value="${i}" ${!within && i === initial ? "selected" : ""}>${row.label}</option>`).join("");
  return `<section class="panel-section">
    <h3>${label}</h3>
    <select class="check-choice" data-study-id="${study.id}" aria-label="${label}">
      ${within ? '<option value="within" selected>Within each lake</option>' : ""}
      ${options}
    </select>
    <div role="status">${comparisonResult(study, within ? "within" : initial)}</div>
    <p>${within ? "The verdict uses 60 separate correlations. Pooling plots or counting species across whole lakes gives a different comparison."
      : capers ? "This verdict uses the 63 invaded lakes. The pooled results count individual plots."
      : "Only the resistance row contributes to our verdict."}</p>
  </section>`;
}

function comparisonResult(study, index) {
  if (index === "within") {
    const evidence = study.tests.find(test => test.id === "plots").E;
    return `<p>${evidence.reason} ${sourceLink(study, evidence.primarySource)}</p>`;
  }
  const row = study.comparisons[index];
  const statistic = study.id === "capers" ? "Pearson’s r" : "Spearman’s ρ";
  return `<p><strong>${statistic} = ${row.r} · p ${row.p} · n = ${row.n.toLocaleString("en-US")}</strong></p>
    <p>${row.note} ${sourceLink(study, row.source)}</p>`;
}

panelContent.addEventListener("change", event => {
  if (!event.target.matches(".check-choice")) return;
  const study = studies.find(item => item.id === event.target.dataset.studyId);
  event.target.nextElementSibling.innerHTML = comparisonResult(study, event.target.value);
});

// The paper stays unchanged underneath removable highlight bands.
const passageNotes = {
  lakes: "Figure 2C rounds the correlation to 0.01 for 63 lakes (p = 0.96). The text reports 0.006.",
  plots: "Of 60 lakes, 23 showed a significant correlation. It was negative in 16 and positive in seven.",
  density: "The three marked estimates are negative with p < 0.05. Open the full excerpt to see the standard errors and t statistics.",
  growth: "The growth regression shows a negative effect (F = 39.02, p < 0.001, R² = 0.673).",
  survey: "The two regressions use the same surveys. Catch share is shown first (R² = 0.798), then catch mass (R² = 0.458).",
  basins: "Table 1 also tests biotic acceptance. Only the resistance row answers this question."
};

const sourceUnavailable = `<p class="source-unavailable">Highlighted excerpt unavailable. Use the PDF page link below to check the original result.</p>`;

panelContent.addEventListener("error", event => {
  if (event.target.matches(".source-page img")) {
    event.target.closest(".source-window").outerHTML = sourceUnavailable;
  }
}, true);

// Display original pixels at reading size. These windows use the same
// 144 dpi coordinate system as the full excerpt and its highlight bands.
function readingView(id, width, height, bands) {
  function clip(x, y, w, h, scale = 1) {
    return `<svg viewBox="${x} ${y} ${w} ${h}" width="${w * scale}" aria-hidden="true">
      <image href="assets/passages/${id}.png" width="${width}" height="${height}"/>
      <g>${bands}</g>
    </svg>`;
  }
  function field(label, ...parts) {
    return `<div><span>${label}</span><div class="paper-pixels">${parts.join("")}</div></div>`;
  }
  let content;
  switch (id) {
    case "basins":
      content = field("Hypothesis", clip(4, 7, 171, 16, 1.4))
        + field("Predictor", clip(373, 7, 159, 16, 1.4))
        + field("Spearman’s ρ", clip(721, 7, 47, 16, 1.7))
        + field("p-value", clip(971, 7, 43, 16, 1.7));
      break;
    case "density":
      content = field("Species", clip(16, 20, 204, 105))
        + field("Estimate", clip(297, 20, 64, 105))
        + field("p-value", clip(529, 20, 64, 105));
      break;
    case "growth":
      content = field("Growth regression", clip(106, 49, 97, 24), clip(204, 49, 99, 24), clip(304, 49, 97, 24));
      break;
    case "survey":
      content = field("Catch share · Figure 4", clip(516, 22, 99, 24), clip(617, 22, 101, 24), clip(720, 22, 101, 24))
        + field("Catch mass · Figure 5", clip(254, 97, 95, 24), clip(350, 97, 98, 24), clip(449, 97, 99, 24));
      break;
    case "lakes":
      content = field("Figure 2C · Invaded lakes", clip(15, 18, 181, 20, 1.25));
      break;
    case "plots":
      content = field("Significant", clip(199, 0, 139, 21))
        + field("Negative", clip(20, 44, 67, 21))
        + field("Positive", clip(28, 66, 99, 21));
      break;
  }
  return `<div class="reading-view reading-${id}" aria-hidden="true">${content}</div>`;
}

function sourceWindow(study, test, source) {
  // An older cached index or a failed optional asset must not block evidence.
  const windowData = typeof passages === "undefined" ? null : passages?.[test.id];
  if (windowData?.study !== study.id || windowData.page !== source.page ||
      !Array.isArray(windowData.region) || !Array.isArray(windowData.marks)) {
    return sourceUnavailable;
  }
  const {region, marks} = windowData;
  const width = 2 * region[2], height = 2 * region[3];
  const bands = marks.map(([x, y, w, h]) =>
    `<rect x="${x}" y="${y}" width="${w}" height="${h}"/>`).join("");
  return `<div class="source-window">
    <div class="source-tools">
      <label><input type="checkbox" checked> Highlights</label>
      <button class="text-action" type="button" aria-expanded="false" aria-controls="source-region" data-zoom>Full excerpt</button>
    </div>
    <div id="source-region" role="region" aria-label="${cite(study)} · ${source.label} · PDF page ${source.page}">
      ${readingView(test.id, width, height, bands)}
      <div class="source-page" style="--region-width:${width}px">
        <img src="assets/passages/${test.id}.png" width="${width}" height="${height}" alt="${source.label} from ${cite(study)}, PDF page ${source.page}" aria-describedby="source-note">
        <svg aria-hidden="true" viewBox="0 0 ${width} ${height}">${bands}</svg>
      </div>
    </div>
    <p id="source-note">${passageNotes[test.id]}</p>
  </div>`;
}

panelContent.addEventListener("click", event => {
  const button = event.target.closest("[data-zoom]");
  if (!button) return;
  const enlarged = button.getAttribute("aria-expanded") !== "true";
  button.setAttribute("aria-expanded", String(enlarged));
  button.textContent = enlarged ? "Key values" : "Full excerpt";
  const region = document.getElementById("source-region");
  if (enlarged && region.scrollWidth > region.clientWidth) {
    region.tabIndex = 0;
    region.focus({preventScroll: true});
  } else {
    region.removeAttribute("tabindex");
  }
  button.closest(".source-window").scrollIntoView({block: "nearest"});
});

function primaryEvidence(study, test) {
  const evidence = test.E;
  const source = study.sources[evidence.primarySource];
  const plot = evidence.plot;
  const figures = evidence.refs.filter(ref => ref !== evidence.primarySource && study.sources[ref].label.startsWith("Figure"));
  let passage;
  if (source.excerpt) {
    passage = `<q>${source.excerpt}</q>`;
  } else if (plot.coefficients) {
    const row = plot.coefficients.find(item => item.species === "Najas minor");
    passage = `<i>${row.species}</i> · Estimate ${row.estimate.toFixed(4)} · SE ${row.se.toFixed(4)} · p ${row.p}`;
  } else {
    passage = `${plot.row} · Number of native species · ρ = ${plot.value} · p = ${plot.p}`;
  }
  return `<figure class="primary-evidence">
    <figcaption>${source.excerpt ? "From the paper" : "Reported table entry"}</figcaption>
    <div>${passage}</div>
    ${sourceWindow(study, test, source)}
    <div class="evidence-links">
      ${outside(study.pdf+"#page="+source.page, source.label+" · "+source.where+" · PDF p. "+source.page, "citation")}
      ${figures.map(ref => sourceLink(study, ref)).join("")}
      ${outside("https://doi.org/"+study.doi, "DOI", "citation")}
      ${alternateLink(study)}
    </div>
  </figure>`;
}

function detailsFor(study, key, test = selected.get(study.id)) {
  const inspect = test === selected.get(study.id) ? "" : `data-inspect="${test.id}"`;
  const part = test[key];
  const otherFields = Object.entries(dimensions).map(([field, item]) =>
    `<button ${inspect} data-detail="${study.id}" data-key="${field}" aria-pressed="${field === key}" aria-label="${item.title}" title="${item.title}">${letter(field)}</button>`
  ).join("");
  const headline = key === "O" ? measures(test) : `<h3>${part.text}</h3>`;
  return `
    <div class="panel-study">${artwork(study)}<div><strong>${cite(study)}</strong><span>${test.name}</span></div></div>
    <div class="detail-controls">
      <div aria-label="Inspect a dimension" role="group">${otherFields}</div>
      <strong>${dimensions[key].title}</strong>
    </div>
    <section class="detail-text">
      ${key === "E" ? `<div class="detail-result">${verdict(test)}<span>${part.conclusiveness} · ${test.C.inference}</span></div>` : ""}
      ${headline}
      ${key === "E" ? `<p class="reason"><strong>Why this verdict?</strong> ${part.reason}</p>
        <p class="limit"><strong>What limits it?</strong> ${part.limitation}</p>
        ${primaryEvidence(study, test)}
        ${evidencePlot(part.plot)}` : ""}
      <p>${part.detail}</p>
      ${key === "H" ? `<p><strong>${part.wording}.</strong> ${part.stage} · We expect a ${part.expectedDirection.toLowerCase()} relationship.</p>` : ""}
      ${key === "E" ? `<p class="plot-origin"><strong>${part.directness}</strong> · ${part.plot.origin} values${part.plot.calculation ? " · " + part.plot.calculation : ""}</p>`
        : `<button class="text-action see-result" ${inspect} data-detail="${study.id}" data-key="E">See the finding and reasoning ${icon("next")}</button>`}
      ${part.note ? `<p class="unit-note"><strong>Unit check.</strong> ${part.note}</p>` : ""}
      ${key === "E" && part.plot.type === "growth" ? growthTable(part.plot) : ""}
      ${key === "E" && part.plot.coefficients ? densityTable(part.plot) : ""}
    </section>
    ${key === "E" ? comparisonCheck(study, test) : ""}
    <section class="panel-section">
      <h3>Source locations</h3>
      <ul class="source-list">${part.refs.map(ref => sourceLink(study, ref, true)).join("")}</ul>
    </section>
    ${key === "E" ? workbookNote(study) : ""}
    ${reference(study)}`;
}

function densityTable(plot) {
  return `<details class="values">
    <summary>Species estimates · Table 1B</summary>
    <p>Each row gives a logistic regression coefficient for native density rank, its standard error (SE) and the p-value beside the t statistic. All models use 2,980 plots with native plants.</p>
    <table class="density-table">
      <thead><tr><th>Species</th><th>Estimate</th><th>SE</th><th>p</th></tr></thead>
      <tbody>${plot.coefficients.map(row => `<tr>
        <th scope="row"><i>${row.species}</i></th>
        <td>${row.estimate.toFixed(4)}</td><td>${row.se.toFixed(4)}</td><td>${row.p}</td>
      </tr>`).join("")}</tbody>
    </table>
  </details>`;
}

function growthTable(plot) {
  return `<details class="values">
    <summary>Reported treatment values</summary>
    <table>
      <thead><tr><th>Species</th><th>Native companions</th><th>Growth (g/g)</th></tr></thead>
      <tbody>${plot.values.map(item => `
        <tr><td>${item.species}</td><td>${item.species - 1}</td>
        <td>${item.mean.toFixed(2)} ± ${item.plusMinus.toFixed(2)}</td></tr>`).join("")}
      </tbody>
    </table>
  </details>`;
}

function paperDetails(study) {
  return `${reference(study)}
    <section class="panel-section"><h3>Tests in this paper</h3>
    ${study.tests.map(test => `
      <button class="test-link" data-pick="${test.id}" data-paper-id="${study.id}">
        ${test.title}${icon("next")}
      </button>`).join("")}
    </section>${workbookNote(study)}`;
}

function extractionTrace(study) {
  const test = selected.get(study.id);
  const trace = extraction[study.id + "/" + test.id];
  const citations = trace.sources.map(({source, first, last}) => {
    const page = study.sources[source].page;
    return outside(study.pdf + "#page=" + page, `PDF p. ${page} · text lines ${first}–${last}`, "citation");
  });
  const symbols = {r: "r", rho: "ρ", R2: "R²", count: "Count", percent: "Percent"};
  const display = (statistic, value) => {
    if (value == null) return "Missing";
    return `${symbols[statistic] || "Unspecified"} = ${String(value).replace("-", "−")}`;
  };
  const trial = (label, run) => `<tr><th scope="row">${label}</th>
    <td>${run.incomplete ? "Incomplete" : display(run.statistic, run.value)}
      ${run.verdict ? `<span>${run.verdict}</span>` : ""}</td>
    <td>${run.correct}/${trace.fields}</td></tr>`;
  return `<details class="values trace">
    <summary>${study.short} · ${test.name}</summary>
    <p><strong>${test.H.text}</strong></p>
    <p>${trace.choice}</p>
    <div class="evidence-links">${citations.join("")}</div>
    <p><strong>${test.E.verdict}.</strong> ${test.E.reason}</p>
    <table>
      <caption>Extraction trial · target ${display(trace.statistic, trace.expected)}</caption>
      <thead><tr><th scope="col">Qwen</th><th scope="col">Model answer</th><th scope="col">Matches</th></tr></thead>
      <tbody>${trial("One call", trace.single)}${trial("Three stages", trace.staged)}</tbody>
    </table>
    <button class="text-action see-result" data-detail="${study.id}" data-key="E">Inspect the evidence ${icon("next")}</button>
  </details>`;
}

function methods() {
  const selection = collection.selection;
  const candidates = selection.distinctByTitleAndYear;
  return `<section class="panel-section">
    <h3>How we reach a verdict</h3>
    <p>For each test we reconstruct a prediction, identify what the researchers measured and ask whether the result points in the predicted direction. We use the paper’s statistical criteria and explain what the design leaves unresolved.</p>
    <p>For example, slower tilapia growth supports a prediction about performance. It cannot tell us whether the fish could establish a population.</p>
    <button class="text-action see-result" data-pick="growth" data-paper-id="gu">Switch to Gu’s growth experiment ${icon("next")}</button>
  </section>
  <section class="panel-section">
    <h3>From paper to plot</h3>
    <p>We chose the tests and checked the methods, tables and figures. A script reads numbers from selected lines of PDF text, counted from the start of each page. We combine them with our interpretation to build each comparison.</p>
    <p>In a separate trial, Qwen read excerpts selected by keyword search. We compared one call with three stages covering study design, results and interpretation.</p>
    <p>The app’s verdict comes from the source review. Matches count agreement on design, statistic, value, statistic unit, response unit, sample size, p-value, citation and verdict.</p>
    ${studies.map(extractionTrace).join("")}
  </section>
  <section class="panel-section">
    <h3>Choosing the studies</h3>
    <p>${collection.canonical} We focus on native species richness. One possible mechanism is competition for resources. Each study uses species richness, the number of distinct species in a community, to describe diversity.</p>
    <p>The ${outside(collection.networkDescription, "original Hi Knowledge network", "citation")} covers 12 hypotheses and about 1,100 publications. We screened the biotic resistance workbook. Among ${selection.titledRows} titled rows on the “${collection.sheet}” sheet, ${selection.freshwaterOnlyRows.length} were tagged freshwater only in column ${selection.habitatColumn} and ${selection.mixedHabitatRows.length} combined freshwater with another habitat. Grouping by title and year gave ${candidates.freshwaterOnly} freshwater-only candidates and ${candidates.mixedHabitat} mixed candidates.</p>
    <p>We chose three freshwater-only papers with traceable empirical tests. Capers compares plant communities at several scales, Gu pairs a field survey with an experiment, and Leprieur studies fish establishment across river basins. We examined the full texts for workbook rows 28, 71 and 95.</p>
    <div class="evidence-links">${outside(collection.network, "Hi Knowledge", "citation")}${outside(collection.workbook, "Expert workbook", "citation")}</div>
  </section>
  <section class="panel-section">
    <h3>Reading the framework</h3>
    <p>The three papers contain six selected tests. Each column shows one test. Choose a different test under the author’s name or select any cell to see the reasoning and the original source. Select a row heading to compare all three studies.</p>
    <dl class="field-guide">${Object.entries(dimensions).map(([key, field]) =>
      `<div><dt><button data-dimension="${key}">${letter(key)}${field.title}</button></dt><dd>${field.hint}</dd></div>`).join("")}
    </dl>
    <p>We split tests when the predictor, outcome, design or spatial comparison changes. Gu’s two catch measures share the same surveys and biomass question. We keep them together. The record structure draws on the ${outside("https://www.hi-knowledge.org/tools/ORKG", "ORKG ecology templates", "citation")}.</p>
  </section>
  <section class="panel-section">
    <h3>Interpreting the evidence</h3>
    <p>In Key differences, switch between growth, establishment and coexistence to check which tests address each definition. The switch changes relevance only. Each verdict stays attached to its original test.</p>
    ${classificationGuide()}
    ${Object.entries(collection.judgments).map(([name, text]) => `<p><strong>${name}.</strong> ${text}</p>`).join("")}
    <p>Neutral can mean that findings vary or that the data leave the question open. For example, denser vegetation predicted lower occurrence for three invaders. The remaining three estimates were inconclusive, so a consistent decline across species remains unresolved.</p>
    <p>We distinguish a paper’s overall conclusion from what each test can establish. Field associations can reflect other influences. Experimental results apply to the treatments and settings tested.</p>
    <p>Each evidence panel includes a short crop of the cited PDF. The default view groups the relevant values from the original page. We added the labels and highlights. Select Full excerpt to see the original layout or open the linked page for context. Our verdict applies to that test. The paper’s conclusion and the workbook classification appear separately below it.</p>
    <p>Version ${collection.version} · Three papers, six selected tests. Automated checks cover workbook selection, PDF page locations, citations and numerical consistency. Independent scientific review is pending.</p>
    <p>AI assisted with organizing the evidence, checking references and building this explorer. The plots show published summaries. The illustrations are decorative.</p>
  </section>`;
}

function openPanel(title, html) {
  document.querySelector("#panel-title").textContent = title;
  panelContent.innerHTML = html;
  panelContent.scrollTop = 0;
  if (!panel.open) panel.showModal();
  else panel.querySelector('[aria-pressed="true"], .dimension-studies button')?.focus({ preventScroll: true });
}

function render() {
  const views = { comparison, plots: plotView, differences: differenceView, graph: graphView };
  view.innerHTML = views[currentView]();
  view.setAttribute("aria-labelledby", currentView);
  document.querySelector(".source-switch").hidden = currentView === "differences";
  document.querySelector(".dimension-picker").hidden = currentView !== "comparison";
  for (const tab of tabs) {
    const active = tab.id === currentView;
    tab.setAttribute("aria-selected", String(active));
    tab.tabIndex = active ? 0 : -1;
  }
}

// Fragment links keep the shared comparison usable on file:// and Pages.
function saveSelection() {
  const params = new URLSearchParams({ view: currentView, dimension: mobileDimension });
  for (const [id, test] of selected) params.set(id, test.id);
  if (definition !== "growth") params.set("definition", definition);
  if (linearGraph) params.set("layout", "text");
  if (showSources.checked) params.set("sources", "1");
  const fragment = "#" + params.toString();
  if (location.hash !== fragment) history.pushState(null, "", fragment);
}

function restoreSelection() {
  const params = new URLSearchParams(location.hash.slice(1));
  currentView = tabs.find(tab => tab.id === params.get("view"))?.id || "comparison";
  mobileDimension = Object.hasOwn(dimensions, params.get("dimension")) ? params.get("dimension") : "H";
  picker.querySelector(`input[value="${mobileDimension}"]`).checked = true;
  definition = Object.hasOwn(definitions, params.get("definition")) ? params.get("definition") : "growth";
  linearGraph = params.get("layout") === "text";
  showSources.checked = params.get("sources") === "1";
  for (const study of studies) {
    selected.set(study.id, study.tests.find(t => t.id === params.get(study.id)) || study.tests[0]);
  }
  if (panel.open) panel.close();
  render();
}

function activateView(id) {
  currentView = id;
  saveSelection();
  render();
  document.getElementById(id).focus({ preventScroll: true });
  if (view.getBoundingClientRect().top < 0) document.querySelector("#explorer").scrollIntoView();
}

function chooseTest(study, testId) {
  const test = study.tests.find(item => item.id === testId);
  selected.set(study.id, test);
  saveSelection();
  render();
  const {scope, limit} = verdictContext[test.id];
  document.querySelector("#status").textContent =
    `${cite(study)}, ${test.name}. ${test.E.verdict}. ${scope}. ${test.E.text} ${limit}`;
}

function downloadData(content, type, filename) {
  const file = new Blob([content], { type });
  const url = URL.createObjectURL(file);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

document.querySelectorAll("[data-icon]").forEach(node => {
  node.outerHTML = icon(node.dataset.icon);
});
document.querySelector("#hypothesis").textContent = collection.hypothesis;
document.querySelector("#prediction").textContent = collection.prediction;
document.querySelector("#network").href = collection.network;
document.querySelector("#download").addEventListener("click", () =>
  downloadData(JSON.stringify(collection, null, 2), "application/json", "biotic-resistance.json"));
showSources.addEventListener("change", () => { saveSelection(); render(); });

const picker = document.createElement("div");
picker.className = "dimension-picker";
picker.setAttribute("role", "radiogroup");
picker.setAttribute("aria-label", "Compare by");
picker.innerHTML = Object.entries(dimensions).map(([key, field]) =>
  `<label><input type="radio" name="dimension" value="${key}" aria-label="${key === "O" ? "Measures (Operationalization)" : field.title}">
    <span>${letter(key)}${key === "O" ? "Measures" : field.title}</span></label>`
).join("");
const pickerTitle = document.createElement("span");
pickerTitle.className = "picker-title";
pickerTitle.textContent = "Compare by";
document.querySelector(".source-switch").before(pickerTitle);
document.querySelector(".toolbar").append(picker);
picker.addEventListener("change", event => {
  mobileDimension = event.target.value;
  saveSelection();
  render();
  document.querySelector("#status").textContent = `Comparing ${dimensions[mobileDimension].title} across three papers.`;
});

view.addEventListener("change", event => {
  if (event.target.name === "definition") {
    definition = event.target.value;
    saveSelection();
    const results = document.getElementById("definition-results");
    results.innerHTML = definitionResults(results.querySelector(".excluded").open);
    document.getElementById("status").textContent = definitions[definition].summary;
    return;
  }
  const select = event.target.closest("select[data-study]");
  if (!select) return;
  const study = studies.find(item => item.id === select.dataset.study);
  chooseTest(study, select.value);
  // The study control is repeated below the mobile row heading.
  const controls = [...view.querySelectorAll(`select[data-study="${study.id}"]`)];
  controls.find(control => control.getClientRects().length)?.focus({ preventScroll: true });
});

document.querySelector('[role="tablist"]').addEventListener("keydown", event => {
  const index = tabs.indexOf(event.target);
  const positions = {
    ArrowRight: (index + 1) % tabs.length,
    ArrowLeft: (index + tabs.length - 1) % tabs.length,
    Home: 0, End: tabs.length - 1
  };
  if (!(event.key in positions)) return;
  event.preventDefault();
  activateView(tabs[positions[event.key]].id);
});

document.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button) return;
  const action = button.dataset;
  if (button.hasAttribute("data-catch-action")) {
    if (selected.get("gu").id === "survey") {
      activateView("plots");
      const target = document.getElementById("plot-gu");
      target.focus({preventScroll: true});
      target.scrollIntoView({block: "nearest"});
    } else {
      const previousMass = view.querySelector("#other-fish").value;
      chooseTest(studies.find(study => study.id === "gu"), "survey");
      const slider = view.querySelector("#other-fish");
      slider.value = previousMass;
      slider.dispatchEvent(new Event("input", { bubbles: true }));
      view.querySelector("[data-catch-action]").focus();
    }
    return;
  }
  if (button.id === "download-graph") {
    downloadData(graphJson, "application/ld+json", "biotic-resistance.jsonld");
    return;
  }
  if (button.id === "graph-layout") {
    linearGraph = !linearGraph;
    saveSelection();
    render();
    document.getElementById("graph-layout").focus({preventScroll:true});
  }
  if (button.getAttribute("role") === "tab") activateView(button.id);
  if (action.view) activateView(action.view);
  if (action.dimension) compareDimension(action.dimension);
  if (action.open === "methods") openPanel("Methodology", methods());
  if (action.open === "publications") {
    openPanel("Sources", `
      <p class="source-help">If a PDF opens on the first page, use the printed page and figure or table number shown with each finding. Abstracts give background. Use the full paper to check numerical results.</p>
      ${studies.map(reference).join("")}
      <section class="panel-section">
        <h3>Hypothesis and annotations</h3>
        <p>Hi Knowledge · Invasion Biology Hypothesis Network</p>
        <div class="evidence-links">${outside(collection.network, "Network", "citation")}${outside(collection.workbook, "Biotic resistance workbook", "citation")}</div>
      </section>`);
  }
  if (action.paper) {
    const study = studies.find(item => item.id === action.paper);
    openPanel("Publication", paperDetails(study));
  }
  if (action.pick) {
    const study = studies.find(item => item.id === action.paperId);
    chooseTest(study, action.pick);
    panel.addEventListener("close", () => {
      const bylines = view.querySelectorAll(`[data-paper="${study.id}"]`);
      [...bylines].find(item => item.getClientRects().length)?.focus({ preventScroll: true });
    }, { once: true });
    openPanel("Study detail", detailsFor(study, "E"));
  }
  if (action.inspect) {
    const study = studies.find(item => item.tests.some(test => test.id === action.inspect));
    const test = study.tests.find(item => item.id === action.inspect);
    openPanel("Study detail", detailsFor(study, action.key || "E", test));
    return;
  }
  if (action.detail) {
    const study = studies.find(item => item.id === action.detail);
    openPanel("Study detail", detailsFor(study, action.key));
  }
});

panel.querySelector(".close").addEventListener("click", () => panel.close());
panel.addEventListener("click", event => {
  if (event.target === panel && event.clientX < panel.getBoundingClientRect().left) panel.close();
});
window.addEventListener("hashchange", restoreSelection);
restoreSelection();
