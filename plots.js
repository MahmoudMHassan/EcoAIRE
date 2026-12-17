// Only published summaries are plotted. The two correlation plots share a domain,
// but each retains its own statistic and unit of observation.
function correlationPlot(plot) {
  const position = (plot.value + 1) * 50;
  const value = plot.value.toFixed(3).replace("-", "−");
  return `
    <div class="coefficient">
      <div class="estimate">${value}</div>
      <div class="axis" aria-hidden="true">
        <i style="left: ${position}%"></i>
        <div class="ticks"><span>−1</span><span>0</span><span>+1</span></div>
      </div>
    </div>
    <div class="plot-stat">p = ${plot.p} · ${plot.n} ${plot.unit}</div>`;
}

function growthPlot(plot) {
  const { r2, p } = plot.regression;
  const bars = plot.values.map(point => `
    <div class="growth-group" style="--height: ${point.mean / 2.2 * 100}%">
      <div class="growth-bar"><b>${point.mean.toFixed(2)}</b></div>
      <span>${point.species}</span>
    </div>`).join("");
  return `
    <div class="growth">${bars}</div>
    <div class="x-label">${plot.x}</div>
    <div class="plot-stat">Bars show five published means · 07p6<br>Authors’ regression on experimental observations<br>Figure 6 · R² = ${r2} · p ${p}</div>`;
}

function horizontalPlot(plot) {
  const counts = plot.type === "counts";
  const total = counts ? plot.values.reduce((sum, item) => sum + item.value, 0) : plot.n;
  const series = plot.values.map(item => `
    <div class="bar-item">
      <span>${item.label}</span><b>${item.value}</b>
      <div class="bar-track"><i style="width: ${item.value / (counts ? total : 1) * 100}%"></i></div>
      ${counts ? "" : `<small>${item.direction} slope · p ${item.p}</small>`}
    </div>`).join("");
  return `
    <div class="horizontal-plot">${series}</div>
    <div class="plot-stat">${total} ${plot.unit}</div>`;
}

function evidencePlot(plot) {
  const types = {
    correlation: correlationPlot,
    growth: growthPlot,
    counts: horizontalPlot,
    regressions: horizontalPlot
  };
  return `
    <figure class="plot">
      <figcaption>${plot.label}</figcaption>
      ${types[plot.type](plot)}
    </figure>`;
}
