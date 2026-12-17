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

const icons = {
  flask: "<path d='M9 3h6M10 3v6L4.4 18.1Q3 21 6.3 21h11.4q3.3 0 1.9-2.9L14 9V3M7 14c4-2 6 2 10 0'/>",
  book: "<path d='M12 6C9 4 5 4 2.5 5v14c3-1 6-1 9.5 1 3.5-2 6.5-2 9.5-1V5C19 4 15 4 12 6Zm0 0v14'/>",
  download: "<path d='M12 3v12m-5-5 5 5 5-5M4 15v4a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-4'/>",
  waves: "<path d='M2 6c4 4 6-4 10 0s6-4 10 0M2 12c4 4 6-4 10 0s6-4 10 0M2 18c4 4 6-4 10 0s6-4 10 0'/>",
  papers: "<path d='M9 3h7l4 4v11H9a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM15 3v5h5M4 7v13a1 1 0 0 0 1 1h11M11 11h6m-6 3h5'/>",
  external: "<path d='M6 18 18 6M6.5 6H18v11.5'/>",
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
  const label = `${source.label} · ${source.where}`;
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

function studyHeader(study) {
  const test = selected.get(study.id);
  const options = study.tests.map(item =>
    `<option value="${item.id}" ${item === test ? "selected" : ""}>${item.name}</option>`
  ).join("");
  const testChoice = study.tests.length === 1
    ? `<span class="fixed-test">${test.name}</span>`
    : `<label class="test-choice">${test.name}${icon("down")}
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
    case "E": return `${verdict(test)}<span>${test.E.text}</span>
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

function comparison() {
  const rows = Object.entries(dimensions).map(([key, field]) => `
    <tr class="${key === mobileDimension ? "current-row" : ""}">
      <th scope="row">
        <div class="row-title">${letter(key)}<div>${field.title}<span>${field.hint}</span></div></div>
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
    return `<article>
      ${studyHeader(study)}
      <div class="plot-body">
        ${evidencePlot(test.E.plot)}
        ${verdict(test)}
        <p>${test.E.text}</p>
        <button class="text-action" data-detail="${study.id}" data-key="E">View evidence ${icon("next")}</button>
        ${inlineSources(study, "E")}
      </div>
    </article>`;
  }).join("");
  return `<div class="plots-grid">${figures}</div>
    <p class="reading-note">${icon("info")} Each plot uses its study’s measure. Correlations, growth ratios and explained variation have different meanings. Compare the direction and context of each finding.</p>`;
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
      title: "Two ways to measure biomass",
      intro: "The denominator changes what a measurement captures.",
      text: "Gu analysed the same 16 surveys twice, using the log of tilapia’s share of total catch mass in Figure 4 and kilograms of tilapia in Figure 5. If the catch of other fish doubles while tilapia mass stays constant, tilapia’s share falls. Both measures address biomass, but only one depends on the rest of the catch.",
      links: [["gu", "ratio"], ["gu", "mass"]]
    },
    {
      title: "From patches to river basins",
      intro: "The ecological unit determines which comparison is possible.",
      text: `${plantScale[plant]} Leprieur counts established non-native fish species across river basins. ${plant === "density" ? "This changes both the predictor, from plant density to fish richness, and the scale." : "Both tests count species, but changing the area changes the comparison."} Two species can share a basin without ever competing in the same patch.`,
      links: [["capers", selected.get("capers").E.refs[0]], ["leprieur", "databases"], ["leprieur", "model"]]
    },
    {
      title: "Establishment and performance",
      intro: "The studies ask different biological questions.",
      text: growth
        ? "Gu placed tilapia in every treatment. A reduction in growth tells us how an invader performs once present. Leprieur asks how many non-native fish species establish. Slower growth can coexist with successful establishment, so the two findings can both be true."
        : "Gu samples fish populations already present. A smaller catch can indicate lower biomass even though the population persists. Leprieur counts established species, so a change in biomass alone could leave the basin’s count unchanged.",
      links: [["gu", "focus"], ["gu", growth ? "experiment" : "catch"], ["leprieur", "table"]]
    },
    {
      title: "What can the design establish?",
      intro: growth ? "A manipulated treatment narrows the causal question." : "All three selected tests are observational.",
      text: growth
        ? "Gu varied fish assemblages and measured growth after two weeks. This supports a response to those treatments. Richness and species identity varied together, limiting attribution to richness alone. The field studies describe associations, even after statistical adjustment."
        : "Fish catches and species inventories record communities as found. Habitat, sampling and opportunities for introduction can affect both native diversity and invader abundance. Leprieur adjusts for six factors, but that cannot reproduce an intervention. Switch Gu to the growth experiment to see what changes.",
      links: [["capers", "analysis"], ["gu", growth ? "growth" : "sites"], ["leprieur", "model"]]
    }
  ];
  return `<div class="difference-heads">${studies.map(studyHeader).join("")}</div>
    <div class="insights">${rows.map(row => `<article>
      <div><h2>${row.title}</h2><p>${row.intro}</p></div>
      <div><p>${row.text}</p>
      <div class="evidence-links">${row.links.map(([id, ref]) => {
        const study = studies.find(item => item.id === id);
        const source = study.sources[ref];
        return outside(`${study.pdf}#page=${source.page}`, `${study.short} · ${source.label} · ${source.where}`, "citation");
      }).join("")}</div></div>
    </article>`).join("")}</div>`;
}

function reference(study) {
  return `<article class="publication">
    <div class="study-heading">${artwork(study)}<strong>${cite(study)}</strong></div>
    <h3>${study.title}</h3>
    <p>${study.authors}. ${study.journal}.</p>
    <div class="evidence-links">
      ${outside(study.pdf, "Full text (PDF)", "citation")}
      ${outside("https://doi.org/" + study.doi, study.doi, "citation")}
    </div>
  </article>`;
}

function workbookNote(study) {
  const { row, stance, predictor, outcome } = study.expert;
  return `<section class="panel-section">
    <h3>How the paper was classified</h3>
    <p>${study.conclusion} ${sourceLink(study, study.conclusionSource)}</p>
    <p>Hi Knowledge marked the paper <strong>${stance}</strong> for “${predictor.toLowerCase()}” and “${outcome.toLowerCase()}”. Each judgment in this explorer refers to the selected test.</p>
    ${outside(collection.workbook, `Expert workbook · ${collection.sheet}, row ${row}`, "citation")}
  </section>`;
}

function detailsFor(study, key) {
  const test = selected.get(study.id);
  const part = test[key];
  const otherFields = Object.entries(dimensions).map(([field, item]) =>
    `<button data-detail="${study.id}" data-key="${field}" aria-pressed="${field === key}" aria-label="${item.title}" title="${item.title}">${letter(field)}</button>`
  ).join("");
  const headline = key === "O" ? measures(test) : `<h3>${part.text}</h3>`;
  return `
    <div class="panel-study">${artwork(study)}<div><strong>${cite(study)}</strong><span>${test.name}</span></div></div>
    <div class="detail-controls">
      <div aria-label="Inspect a dimension" role="group">${otherFields}</div>
      <strong>${dimensions[key].title}</strong>
    </div>
    <section class="detail-text">
      ${key === "E" ? `<div class="detail-result">${verdict(test)}${sourceLink(study, part.refs[0])}</div>` : ""}
      ${headline}
      ${key === "E" ? evidencePlot(part.plot) : ""}
      <p>${part.detail}</p>
      ${part.note ? `<p class="unit-note"><strong>Unit check.</strong> ${part.note}</p>` : ""}
      ${key === "E" && part.plot.type === "growth" ? growthTable(part.plot) : ""}
    </section>
    <section class="panel-section">
      <h3>Source locations</h3>
      <ul class="source-list">${part.refs.map(ref => sourceLink(study, ref, true)).join("")}</ul>
    </section>
    ${key === "E" ? workbookNote(study) : ""}
    ${reference(study)}`;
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

function methods() {
  const selection = collection.selection;
  const candidates = selection.distinctByTitleAndYear;
  return `<section class="panel-section">
    <h3>Choosing the studies</h3>
    <p>The biotic resistance hypothesis predicts that native diversity limits invasion. One possible mechanism is competition for resources. Each study uses species richness, the number of distinct species in a community, to describe diversity.</p>
    <p>The ${outside(collection.networkDescription, "original Hi Knowledge network", "citation")} covers 12 hypotheses and about 1,100 publications. We screened the biotic resistance workbook. Among ${selection.titledRows} titled rows on the “${collection.sheet}” sheet, ${selection.freshwaterOnlyRows.length} were tagged freshwater only in column ${selection.habitatColumn} and ${selection.mixedHabitatRows.length} combined freshwater with another habitat. Grouping by title and year gave ${candidates.freshwaterOnly} freshwater-only candidates and ${candidates.mixedHabitat} mixed candidates.</p>
    <p>We chose three freshwater-only papers with traceable empirical tests. Capers compares plant communities at several scales, Gu pairs a field survey with an experiment, and Leprieur studies fish establishment across river basins. We examined the full texts for workbook rows 28, 71 and 95.</p>
    <div class="evidence-links">${outside(collection.network, "Hi Knowledge", "citation")}${outside(collection.workbook, "Expert workbook", "citation")}</div>
  </section>
  <section class="panel-section">
    <h3>Reading the framework</h3>
    <p>Each column shows one test. Choose a different test under the author’s name or select any cell to see the reasoning and the original source.</p>
    <dl class="field-guide">${Object.entries(dimensions).map(([key, field]) =>
      `<div><dt>${letter(key)}${field.title}</dt><dd>${field.hint}</dd></div>`).join("")}
    </dl>
    <p>We checked predictions against introductions, variables and settings against methods, and findings against results, tables and figure axes. The record structure draws on the ${outside("https://www.hi-knowledge.org/tools/ORKG", "ORKG ecology templates", "citation")}.</p>
  </section>
  <section class="panel-section">
    <h3>Interpreting the evidence</h3>
    ${Object.entries(collection.judgments).map(([name, text]) => `<p><strong>${name}.</strong> ${text}</p>`).join("")}
    <p>We distinguish a paper’s overall conclusion from what each test can establish. Field associations can reflect other influences. Experimental results apply to the treatments and settings tested.</p>
    <p>AI assisted with organizing the evidence, checking references and building this explorer. The plots show published summaries. The illustrations are decorative.</p>
  </section>`;
}

function openPanel(title, html) {
  document.querySelector("#panel-title").textContent = title;
  panelContent.innerHTML = html;
  panelContent.scrollTop = 0;
  if (!panel.open) panel.showModal();
  else panel.querySelector('[aria-pressed="true"]')?.focus({ preventScroll: true });
}

function render() {
  const views = { comparison, plots: plotView, differences: differenceView };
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

function activateView(id) {
  currentView = id;
  render();
  document.getElementById(id).focus({ preventScroll: true });
  if (view.getBoundingClientRect().top < 0) document.querySelector("#explorer").scrollIntoView();
}

function chooseTest(study, testId) {
  const test = study.tests.find(item => item.id === testId);
  selected.set(study.id, test);
  render();
  document.querySelector("#status").textContent = `${cite(study)}, ${test.name}. ${test.E.verdict}. ${test.E.text}`;
}

function downloadData() {
  const file = new Blob([JSON.stringify(collection, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(file);
  const link = document.createElement("a");
  link.href = url;
  link.download = "biotic-resistance.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

document.querySelectorAll("[data-icon]").forEach(node => {
  node.outerHTML = icon(node.dataset.icon);
});
document.querySelector("#hypothesis").textContent = collection.hypothesis;
document.querySelector("#prediction").textContent = collection.prediction;
document.querySelector("#network").href = collection.network;
document.querySelector("#download").addEventListener("click", downloadData);
showSources.addEventListener("change", render);

const picker = document.createElement("label");
picker.className = "dimension-picker";
picker.innerHTML = `<select aria-label="Dimension to compare">${Object.entries(dimensions).map(([key, field]) =>
  `<option value="${key}">${field.title}</option>`).join("")}</select>${icon("down")}`;
document.querySelector(".toolbar").insertBefore(picker, document.querySelector(".source-switch"));
picker.addEventListener("change", event => {
  mobileDimension = event.target.value;
  render();
});

view.addEventListener("change", event => {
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
  if (button.getAttribute("role") === "tab") activateView(button.id);
  if (action.view) activateView(action.view);
  if (action.open === "methods") openPanel("Methodology", methods());
  if (action.open === "publications") {
    openPanel("Sources", studies.map(reference).join("") + `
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
  if (action.detail) {
    const study = studies.find(item => item.id === action.detail);
    openPanel("Study detail", detailsFor(study, action.key));
  }
});

panel.querySelector(".close").addEventListener("click", () => panel.close());
panel.addEventListener("click", event => {
  if (event.target === panel && event.clientX < panel.getBoundingClientRect().left) panel.close();
});
render();
