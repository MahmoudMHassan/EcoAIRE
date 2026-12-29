const { test } = require("node:test");
const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");
const fs = require("node:fs");
const http = require("node:http");
const data = require("../data/processed/studies.json");
const reference = require("../experiments/pilot/reference.json");

const path = require("node:path");
const os = require("node:os");
const { files, stageSite } = require("../scripts/stage_site");
const widths = [320,360,369,370,375,390,412,480,520,521,600,690,691,768,820,899,900,901,965,966,1024,1139,1140,1141,1280,1330,1331,1440,1920];

async function checkSurveyRows(figure) {
  // Independent of the JSON used to render the chart. Gu, Figures 4 and 5.
  const rows = await figure.locator(".bar-item").evaluateAll(items =>
    items.map(item => [...item.querySelectorAll("span, b, small")].map(el => el.textContent)));
  assert.deepEqual(rows, [
    ["Log catch share", "0.798", "Negative slope · p < 0.001"],
    ["Catch mass", "0.458", "Negative slope · p = 0.004"]
  ], "Gu Figures 4–5 must retain their measurement, R² and p-value");
}

// Read what a reviewer sees without opening the panel. Keep these expectations
// independent of the interface so a stale qualifier after a switch fails.
const scopes = {
  lakes: ["Inconclusive in invaded lakes", "First establishment was unmeasured"],
  plots: ["Mixed across lakes", "37 no clear trend"],
  density: ["Partial evidence for density", "Density alone cannot isolate a richness effect"],
  growth: ["Growth in this experiment", "Establishment was unmeasured"],
  survey: ["Catch association", "same five sites repeatedly"],
  basins: ["Inconclusive across basins", "individual introductions"]
};

async function checkFindings(page, records) {
  const visible = await page.locator("#view .finding:visible").evaluateAll(items =>
    items.map(item => [".verdict", ".verdict-scope", ".verdict-limit"].map(selector =>
      item.querySelector(selector).innerText)));
  assert.equal(visible.length, records.length);
  for (const [i, record] of records.entries()) {
    const [scope, limitation] = scopes[record.id];
    assert.equal(visible[i][0], record.E.verdict);
    assert.equal(visible[i][1], scope);
    assert(visible[i][2].includes(limitation), record.id + ": " + visible[i][2]);
  }
}

async function checkTraces(page, records) {
  await page.click('nav [data-open="methods"]');
  const traces = page.locator("#panel-content .trace");
  assert.equal(await traces.count(), records.length);
  for (const [i, record] of records.entries()) {
    const study = data.studies[i];
    const trace = traces.nth(i);
    await trace.locator("summary").press("Enter");
    const body = await trace.innerText();
    assert(body.includes(record.H.text) && body.includes(record.E.reason));
    const target = reference[study.id + "/" + record.id];
    assert((await trace.locator("caption").innerText()).includes(String(target.value).replace("-", "−")));
    const plotPages = {lakes: 4, plots: 3, density: 6, growth: 6, survey: 6, basins: 4};
    assert.equal(await trace.locator("a").first().getAttribute("href"),study.pdf + "#page=" + plotPages[record.id]);
    assert.equal(await trace.locator("tbody tr").count(), 2);
    if (record.id === "growth") {
      const staged = trace.locator("tbody tr").last();
      assert((await staged.innerText()).includes("0.673"));
      assert.equal(await staged.locator("span").innerText(), "Contradicts");
      assert.equal(await staged.locator("td").last().innerText(), "5/9");
    }
    assert(await page.locator("#panel-content").evaluate(el=>el.scrollWidth <= el.clientWidth));
  }
  await traces.nth(1).getByRole("button",{name:"Inspect the evidence"}).click();
  assert((await page.innerText(".reason")).includes(records[1].E.reason));
  await page.keyboard.press("Escape");
}

async function checkCharts(page, records) {
  await checkFindings(page, records);
  const charts = page.locator("#view figure");
  assert.deepEqual(await charts.locator("figcaption").allTextContents(), records.map(r=>r.E.plot.label));
  for (const [i,record] of records.entries()) {
    const plot = record.E.plot;
    const figure = charts.nth(i);
    const stats = await figure.locator(".plot-stat").innerText();
    if (plot.type === "correlation") {
      assert.equal(await figure.locator(".estimate").innerText(), plot.value.toFixed(3).replace("-", "−"));
      assert.equal(stats, `p = ${plot.p} · ${plot.n} ${plot.unit}`);
    } else if (plot.type === "growth") {
      assert.deepEqual(await figure.locator(".growth-bar b").allTextContents(), ["1.98","1.02","0.89","0.64","0.38"]);
      assert.match(stats,/five published means.*07p6\s+Authors’ regression on experimental observations\s+Figure 6 · R² = 0.673 · p < 0.001/);
    } else {
      assert.deepEqual(await figure.locator(".bar-item b").allTextContents(), plot.values.map(v=>String(v.value)));
      assert.deepEqual(await figure.locator(".bar-item span").allTextContents(), plot.values.map(v=>v.label));
      if (plot.type === "regressions") {
        await checkSurveyRows(figure);
      }
    }
  }
}

async function checkGraphDownload(page) {
  const [file] = await Promise.all([
    page.waitForEvent("download", {timeout: 10000}),
    page.getByRole("button", {name: /JSON-LD/}).click()
  ]);
  assert.equal(file.suggestedFilename(), "biotic-resistance.jsonld");
  const content = fs.readFileSync(await file.path());
  assert(content.equals(fs.readFileSync(path.join(__dirname, "../data/processed/biotic-resistance.jsonld"))));
  assert.equal(JSON.parse(content)["@graph"].filter(node=>node["@type"]==="Test").length, 6);
}

async function checkGraph(page, records) {
  await page.click("#graph");
  assert((await page.innerText(".graph-root")).includes(data.canonical));
  assert.equal(await page.locator(".graph-root a").last().getAttribute("href"),data.studies[0].pdf+"#page=1");
  assert.equal(await page.locator(".branch.manipulated").count(), records[1].id==="growth"?1:0);
  await checkFindings(page, records);
  const branches = page.locator(".branch");
  assert.equal(await branches.count(),3);
  for (const [i,record] of records.entries()) {
    const branch = branches.nth(i);
    const fields = branch.locator(".graph-node");
    assert.deepEqual(await fields.evaluateAll(nodes=>nodes.map(n=>n.dataset.key)),["H","C","O","E"]);
    const content = await branch.innerText();
    for (const value of [record.H.text,record.C.text,record.O.predictor,record.O.outcome,
      record.H.stage,record.E.text,record.E.verdict]) assert(content.includes(value),record.id+": "+value);
    if (record.id === "survey") {
      assert.equal(await branch.locator(".graph-stat").innerText(),
        "Log catch share R² = 0.798 · Catch mass R² = 0.458");
    }
    const expected = {lakes:"0.006",plots:"16 of 60",density:"3 of 6",growth:"0.673",survey:"0.458",basins:"−0.034"};
    assert((await branch.locator(".graph-stat").innerText()).includes(expected[record.id]));
  }
  assert((await page.innerText(".graph-insight")).includes(records[1].id==="growth"?"Slower growth":"smaller catch"));
}

const alternatives = {
  capers: ["PubMed abstract", "https://pubmed.ncbi.nlm.nih.gov/18229847/"],
  gu: ["FAO AGRIS abstract", "https://agris.fao.org/search/en/providers/122436/records/67599e1bc7a957febdfe9068"],
  leprieur: ["PLOS full text (HTML)", "https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.0060028"]
};

async function checkLayouts(page, t) {
  for (const tab of ["comparison","plots","graph","differences"]) {
    await page.click("#"+tab);
    for (const width of widths) {
      await page.setViewportSize({width,height:800});
      const overflow = await page.evaluate(async () => {
        await document.fonts.ready;
        return document.documentElement.scrollWidth - innerWidth;
      });
      assert(overflow <= 0, `${tab} at ${width}px overflows by ${overflow}px`);
      if (tab === "comparison") {
        const summary = page.locator(".synthesis");
        assert(await summary.isVisible(), `Missing study summary at ${width}px`);
        assert(await summary.evaluate(el => el.getBoundingClientRect().bottom + window.scrollY < window.innerHeight));
      }
      if (tab==="graph" && width===320) {
        await page.locator(".graph-node[data-detail=gu][data-key=E]").click();
        await page.locator(".primary-evidence").waitFor();
        await page.keyboard.press("Escape");
      }
      if (tab === "comparison" && width === 320) {
        const picker = page.getByRole("radiogroup", {name: "Compare by"});
        assert.equal(await picker.getByRole("radio").count(), 4);
        await picker.locator("input:checked").press("ArrowRight");
        assert(await picker.locator("input[value=O]").isChecked());
        for (const key of "HOCE") {
          await picker.locator(`input[value="${key}"]`).check();
          assert.equal(await page.locator(".current-row .row-title .letter").innerText(),key);
          assert.equal(await page.locator(`#view [data-key="${key}"]:visible`).count(),3);
          assert.equal(await page.locator("#view .cell:visible").count(),3);
        }
        await checkFindings(page, data.studies.map(study => study.tests.at(-1)));
        await page.click(".current-row .row-title .field-E");
        await page.click('.dimension-studies [data-detail="gu"]');
        assert.match(await page.innerText(".panel-study"), /River survey/);
        await page.keyboard.press("Escape");
        await page.locator('#view [data-detail="capers"][data-key="E"]:visible').click();
        await page.click(".values summary");
        assert(await page.locator("#panel-content").evaluate(el=>el.scrollWidth <= el.clientWidth), "mobile evidence panel overflow");
        await page.keyboard.press("Escape");
        await checkTraces(page, data.studies.map(study => study.tests.at(-1)));
      }
    }
    t.diagnostic(tab+" widths: "+widths.join(", "));
  }
}

async function checkDimensionLinks(page) {
  for (const key of "HOCE") {
    const trigger = page.locator(`.row-title[data-dimension="${key}"]`);
    if (key === "E") await trigger.locator(".field-E").click();
    else await trigger.press("Enter");
    const choices = page.locator(".dimension-studies button");
    assert.equal(await choices.count(), 3);
    await choices.nth(1).click();
    assert.equal(await page.locator(".detail-controls [aria-pressed=true]").getAttribute("data-key"), key);
    await page.click(".detail-controls .field-E");
    assert.match(await page.innerText(".panel-study"), /Growth experiment/);
    await page.locator(".primary-evidence").waitFor();
    await page.keyboard.press("Escape");
    assert(await trigger.evaluate(el => el === document.activeElement));
  }
  await page.click('nav [data-open="methods"]');
  await page.click(".field-guide .field-E");
  await page.click('.dimension-studies [data-detail="leprieur"]');
  assert.match(await page.innerText(".primary-evidence"), /0.034/);
  await page.keyboard.press("Escape");
}

async function checkExcerptFallback(browser, base) {
  // Isolate deliberate network failures from the normal no-errors smoke test.
  for (const resource of ["data/passages.js", "assets/passages/growth.png"]) {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    try {
      await page.route(new URL(resource, base).href, route => route.abort());
      await page.goto(base);
      await page.click('.cell-H[data-detail="gu"]');
      await page.click(".detail-controls .field-E");
      await page.locator(".source-unavailable").waitFor({timeout:5000});
      assert.match(await page.innerText(".primary-evidence q"), /growth of Nile tilapia/);
      assert.match(await page.locator(".primary-evidence a").first().getAttribute("href"), /#page=6$/);
      assert(await page.locator(".detail-text .plot").isVisible());
      assert.deepEqual(errors, []);
    } finally {
      await page.close();
    }
  }
}

test("static explorer", async t => {
  const root = process.env.SITE_OUTPUT || fs.mkdtempSync(path.join(os.tmpdir(),"eco-site-"));
  if (process.env.SITE_OUTPUT) fs.mkdirSync(root);
  else t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
  stageSite(root);
  const fallback = !fs.existsSync(chromium.executablePath()) && fs.existsSync("/usr/bin/google-chrome")
    ? "/usr/bin/google-chrome" : undefined;
  const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || fallback});

  const page = await browser.newPage();
  page.setDefaultTimeout(process.env.SITE_URL ? 20000 : 5000);
  await page.context().tracing.start({ screenshots: true, snapshots: true });
  let success = false;
  t.after(async () => {
    if (!success) {
      fs.mkdirSync("test-results",{recursive:true});
      await page.screenshot({path:"test-results/failure.png",fullPage:true,timeout:3000}).catch(()=>{});
      fs.writeFileSync("test-results/browser.json",JSON.stringify({url:page.url(),errors},null,2));
    }
    await page.context().tracing.stop(success ? {} : {path:"test-results/trace.zip"});
    await browser.close();
  });
  const errors = [];
  page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
  page.on("pageerror", e => errors.push(e.message));
  page.on("requestfailed", r => {
    const reason = r.failure()?.errorText;
    // Chromium can cancel a duplicate favicon fetch during hash changes.
    // The same file must still pass byte comparison and image decoding.
    if (reason === "net::ERR_ABORTED" && r.url().endsWith("/assets/mark.svg")) return;
    errors.push(reason+" "+r.url());
  });
  page.on("response", r => { if (r.status() >= 400) errors.push(r.url()); });
  const server = http.createServer((req, res) => {
    const file = req.url.replace(/^\/EcoAIRE\//,"") || "index.html";
    if (!files.includes(file)) return res.writeHead(404).end();
    const types = {jsonld:"application/ld+json",png:"image/png",js:"text/javascript",css:"text/css",html:"text/html",svg:"image/svg+xml"};
    res.setHeader("Cache-Control", "public, max-age=600");
    res.setHeader("Content-Type",types[file.split(".").pop()] || "application/octet-stream");
    res.end(fs.readFileSync(path.join(root,file)));
  });
  await new Promise(resolve => server.listen(0,"127.0.0.1",resolve));
  t.after(() => server.close());
  await page.goto(pathToFileURL(path.join(root,"index.html")).href);
  await page.getByText("Biotic resistance",{exact:true}).waitFor();
  await page.click("#plots");
  await page.locator("#view figure").first().waitFor();
  await page.click("#graph");
  await checkGraphDownload(page);
  const base = process.env.SITE_URL || `http://127.0.0.1:${server.address().port}/EcoAIRE/`;
  await page.goto(base);
  for (const file of files) {
    const response = await page.request.get(new URL(file,base).href);
    assert.equal(response.status(),200,file);
    assert((await response.body()).equals(fs.readFileSync(path.join(root,file))), file+" differs from tested build");
  }
  await page.evaluate(async () => {
    for (const url of ["assets/mark.svg","assets/studies.webp","assets/lake.webp"]) {
      const image = new Image();
      image.src = url;
      await image.decode();
    }
  });
  assert(await page.evaluate(async () => {
    await document.fonts.ready;
    return document.fonts.size === 2 && [...document.fonts].every(font=>font.status==="loaded");
  }),"Both local fonts loaded");
  const synthesis = page.locator(".introduction .synthesis");
  assert.match(await synthesis.innerText(), /experiment.*tilapia grew less.*no clear decline/);
  if (process.env.CAPTURE_SCREENSHOTS) {
    await page.setViewportSize({width:1440,height:1000});
    await page.evaluate(()=>document.fonts.ready);
    await page.screenshot({path:"screenshots/comparison.png",fullPage:true});
    await page.click('#view [data-detail="gu"][data-key="E"]');
    await page.locator("dialog[open]").waitFor();
    await page.screenshot({path:"screenshots/evidence-detail.png",animations:"disabled"});
    await page.keyboard.press("Escape");
  }
  await page.locator("#view .matrix").waitFor();
  assert.deepEqual(await page.locator("#view .test-count:visible").allTextContents(), ["1 of 3", "1 of 2", "1 of 1"]);
  await checkDimensionLinks(page);
  await checkExcerptFallback(browser, base);
  const select = (id, value) => page.locator(`select[data-study="${id}"]:visible`).selectOption(value);
  for (const plant of data.studies[0].tests) {
    for (const fish of data.studies[1].tests) {
      await page.click("#comparison");
      await select("capers",plant.id);
      await select("gu",fish.id);
      await checkFindings(page, [plant, fish, data.studies[2].tests[0]]);
      await checkTraces(page, [plant, fish, data.studies[2].tests[0]]);
      assert((await page.locator("#status").textContent()).includes(scopes[fish.id][0]));
      for (const [i,record] of [plant,fish,data.studies[2].tests[0]].entries()) {
        const study = data.studies[i];
        for (const key of "HOCE") {
          const button = page.locator(`#view [data-detail="${study.id}"][data-key="${key}"]`);
          const content = await button.innerText();
          for (const value of key === "O" ? [record.O.predictor,record.O.outcome] : [record[key].text]) {
            assert(content.includes(value),study.id+"/"+record.id+"/"+key);
          }
          await button.click();
          assert.equal(await page.locator(".detail-controls [aria-pressed=true]").getAttribute("data-key"),key);
          assert((await page.innerText("#panel-content")).includes(record[key].detail),record.id+"/"+key);
          const links = await page.locator(".source-list a").evaluateAll(nodes=>nodes.map(a=>a.href));
          assert.deepEqual(links,record[key].refs.map(r=>study.pdf+"#page="+study.sources[r].page));
          if (key === "E") {
            const evidence = record.E;
            const source = study.sources[evidence.primarySource];
            const entry = page.locator(".primary-evidence");
            assert((await page.innerText(".reason")).includes(evidence.reason));
            assert((await page.innerText(".limit")).includes(evidence.limitation));
            const reading = entry.locator(".reading-view");
            assert(await reading.isVisible());
            assert(await reading.evaluate(el => el.scrollWidth <= el.clientWidth));
            assert(await reading.locator("svg").evaluateAll(nodes => nodes.length > 0 &&
              nodes.every(svg => {
                const b = svg.viewBox.baseVal;
                const image = svg.querySelector("image");
                return b.x >= 0 && b.y >= 0 && b.x+b.width <= image.width.baseVal.value &&
                  b.y+b.height <= image.height.baseVal.value && svg.getBoundingClientRect().height >= 14;
              })));
            if (record.id === "basins") {
              assert.deepEqual(await reading.locator("span").allTextContents(),
                ["Hypothesis","Predictor","Spearman’s ρ","p-value"]);
            }
            const crop = entry.locator(".source-page img");
            assert.equal(await crop.getAttribute("src"), `assets/passages/${record.id}.png`);
            await crop.evaluate(img => img.decode());
            assert.equal(await entry.locator(".source-page rect").count(),
              {lakes:2, plots:3, density:3, growth:2, survey:2, basins:3}[record.id]);
            const anchors = entry.locator("a:not(.alternate)");
            const fallback = entry.locator(".alternate");
            assert.equal(await fallback.innerText(), alternatives[study.id][0]);
            assert.equal(await fallback.getAttribute("href"), alternatives[study.id][1]);
            assert.equal(await anchors.first().getAttribute("href"),study.pdf+"#page="+source.page);
            assert.equal(await anchors.last().getAttribute("href"),"https://doi.org/"+study.doi);
            assert((await anchors.first().innerText()).includes(source.where+" · PDF p. "+source.page));
            if (source.excerpt) assert.equal(await entry.locator("q").textContent(),source.excerpt);
            else assert((await entry.innerText()).includes(record.id==="density"?"Najas minor · Estimate -0.4315":"ρ = -0.034 · p = 0.400"));
            if (record.id === "survey") {
              await checkSurveyRows(page.locator("#panel-content figure.plot"));
              for (const [index, label] of [[1, "Figure 4"], [2, "Figure 5"]]) {
                assert.equal(await anchors.nth(index).innerText(), label + " · 07p7");
                assert.equal(await anchors.nth(index).getAttribute("href"), study.pdf + "#page=7");
              }
            }
            if (record.id==="growth") assert.equal(await anchors.nth(1).getAttribute("href"),study.pdf+"#page=8");
          }
          if (key === "E" && record.id === "density") {
            await page.click(".values summary");
            const rows = page.locator(".density-table tbody tr");
            assert.equal(await rows.count(), 6);
            assert.deepEqual(await rows.nth(4).locator("td").allTextContents(), ["-0.4315","0.0972","< 0.0001"]);
          }
          if (key === "E" && study.comparisons && record.id !== "density") {
            const control = page.locator(".check-choice");
            const result = page.locator("#panel-content [role=status]");
            const initial = {lakes:"Invaded lakes", plots:"Within each lake", basins:"Biotic resistance"};
            assert.equal(await control.locator("option:checked").innerText(),initial[record.id]);
            if (record.id==="plots") {
              assert((await result.innerText()).includes(record.E.reason));
            } else {
              assert((await result.innerText()).includes("n = " + record.E.plot.n));
            }
            for (const [index,row] of study.comparisons.entries()) {
              await control.selectOption(String(index));
              assert((await result.innerText()).includes(String(row.r)));
            }
            if (record.id==="plots") {
              await control.selectOption("within");
              assert((await result.innerText()).includes(record.E.reason));
            }
          }
          await page.keyboard.press("Escape");
          assert(await button.evaluate(b=>b===document.activeElement));
        }
      }
      await checkGraph(page, [plant,fish,data.studies[2].tests[0]]);
      if (process.env.CAPTURE_SCREENSHOTS && plant.id==="lakes" && fish.id==="growth") {
        await page.screenshot({path:"screenshots/hypothesis-graph.png",fullPage:true,animations:"disabled"});
      }
      await page.click("#plots");
      await checkCharts(page, [plant, fish, data.studies[2].tests[0]]);
      assert((await page.innerText("#view")).includes(fish.id==="growth"?"0.673":"0.798"));
      await page.keyboard.press("ArrowRight");
      assert.equal(await page.getAttribute("#differences","aria-selected"),"true");
      if (process.env.CAPTURE_SCREENSHOTS && plant.id==="lakes" && fish.id==="growth") {
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.screenshot({path:"screenshots/key-differences.png",animations:"disabled"});
      }
      const [c,g,l] = data.studies.map(s=>s.pdf+"#page=");
      assert.deepEqual(await page.locator(".insights a").evaluateAll(links=>links.map(a=>a.href)), [
        g+7,g+7,c+({lakes:5,plots:3,density:7}[plant.id]),l+5,l+6,
        g+3,g+(fish.id==="growth"?8:4),l+4,c+3,g+(fish.id==="growth"?4:3),l+6
      ]);
      assert((await page.innerText("#view")).includes(fish.id==="growth"?"Gu varied":"All three selected"));
    }
  }
  await page.reload();
  await page.locator("#differences[aria-selected=true]").waitFor();
  assert.equal(await page.locator('select[data-study="gu"]:visible').inputValue(), "survey");
  await page.goBack();
  await page.locator("#plots[aria-selected=true]").waitFor();
  await page.click("#plots");
  await page.keyboard.press("End");
  assert.equal(await page.getAttribute("#graph","aria-selected"), "true");
  await page.locator(".source-switch").click();
  for (const study of data.studies) {
    const record = study.tests.at(-1);
    for (const key of "HOCE") {
      const step = page.locator(`.graph-node[data-detail="${study.id}"][data-key="${key}"]`);
      const hrefs = await step.locator("..").locator("a").evaluateAll(links=>links.map(a=>a.href));
      assert.deepEqual(hrefs,record[key].refs.map(ref=>study.pdf+"#page="+study.sources[ref].page));
    }
  }
  await page.locator("#graph-layout").press("Enter");
  await page.reload();
  await page.locator("#graph-paths.linear").waitFor();
  await checkGraphDownload(page);
  await checkFindings(page, data.studies.map(study => study.tests.at(-1)));
  const node = page.locator(".graph-node[data-detail=capers][data-key=O]");
  await node.press("Enter");
  await page.getByRole("dialog",{name:"Study detail"}).waitFor();
  await page.keyboard.press("Escape");
  assert(await node.evaluate(n=>document.activeElement===n));
  await page.locator("#graph-layout").press("Space");
  await page.locator("#graph-paths.tree").waitFor();
  await page.locator(".source-switch").click();
  await page.focus("#graph");
  await page.keyboard.press("Home");
  await page.keyboard.press("Tab");
  assert.equal(await page.evaluate(()=>document.activeElement.id), "show-sources");
  await page.locator(".source-switch").click();
  await page.locator(".inline-sources a").first().waitFor();
  for (const action of ["methods","publications"]) {
    await page.click(`nav [data-open="${action}"]`);
    await page.getByRole("dialog",{name:action==="methods"?"Methodology":"Sources"}).waitFor();
    if (action==="methods") {
      assert.match(await page.innerText("#panel-content"),/170 titled rows.*15 were tagged freshwater only.*5 combined/);
      assert.equal(await page.locator(".field-guide dt").count(),4);
    } else {
      assert.deepEqual(await page.locator(".publication a").evaluateAll(links=>links.map(a=>a.href)),
        data.studies.flatMap(s=>[s.pdf,"https://doi.org/"+s.doi,alternatives[s.id][1]]));
    }
    await page.keyboard.press("Escape");
  }
  const download = page.waitForEvent("download");
  await page.click("#download");
  assert.deepEqual(JSON.parse(fs.readFileSync(await (await download).path())),data);
  await checkLayouts(page,t);
  await page.setViewportSize({width:360,height:800});
  const slider = page.getByRole("slider",{name:/Other fish/});
  assert.match(await page.innerText(".catch-example output"),/10 kg ÷ 20 kg = 50%/);
  await slider.press("End");
  assert.match(await page.innerText(".catch-example output"),/10 kg ÷ 100 kg = 10%/);
  await slider.press("Home");
  assert.match(await page.innerText(".catch-example output"),/10 kg ÷ 10 kg = 100%/);
  await page.click('nav [data-open="methods"]');
  await page.click(".see-result");
  assert.equal(await page.locator(".primary-evidence q").textContent(),data.studies[1].sources.experimentResults.excerpt);
  await page.click('.detail-controls [data-key="H"]');
  await page.click(".see-result");
  assert.equal(await page.locator('.detail-controls [aria-pressed=true]').getAttribute("data-key"),"E");
  await page.keyboard.press("Escape");
  await page.click("#comparison");
  await page.reload();
  assert(await page.getByRole("radio",{name:"Evidence"}).isChecked());
  assert.equal(await page.locator('select[data-study="gu"]:visible').inputValue(),"growth");
  assert(await page.locator("#show-sources").isChecked());
  await page.click("#differences");
  assert(await page.getByText("Gu’s separate river survey").isVisible());
  for (let i=0; i<4; i++) await slider.press("ArrowRight");
  await page.getByRole("button",{name:"Switch Gu to River survey"}).press("Enter");
  assert.equal(await page.locator('select[data-study="gu"]:visible').inputValue(), "survey");
  assert.match(await page.innerText(".catch-example output"), /10 kg ÷ 40 kg = 25%/);
  assert(await page.locator("[data-catch-action]").evaluate(el=>el===document.activeElement));
  await page.keyboard.press("Enter");
  await page.locator("#plots[aria-selected=true]").waitFor();
  assert(await page.locator("#plot-gu").evaluate(el => el === document.activeElement));
  assert(await page.locator("#plot-gu figure").evaluate(el => {
    const rect = el.getBoundingClientRect();
    return rect.top >= 0 && rect.bottom <= innerHeight;
  }), "The survey shortcut brings both regressions into view");
  await checkSurveyRows(page.locator("#plot-gu"));
  await page.goBack();
  await page.locator("#differences[aria-selected=true]").waitFor();
  await page.goBack();
  await page.getByText("Gu’s separate river survey").waitFor();
  await page.goto(page.url().split("#")[0]+"#view=invalid&gu=missing");
  await page.locator("#comparison[aria-selected=true]").waitFor();
  assert.equal(await page.locator('select[data-study="gu"]:visible').inputValue(), "growth");
  await page.goto(base+"#view=differences&definition=invalid");
  const radio = id => page.locator(`input[name=definition][value=${id}]`);
  const relevant = () => page.locator(".endpoint-list li").evaluateAll(rows =>
    Object.fromEntries(rows.map(row => [row.querySelector("button").dataset.inspect, row.querySelector("strong").textContent])));
  const outside = {lakes:"Outside scope",plots:"Outside scope",density:"Outside scope",
    growth:"Outside scope",survey:"Outside scope",basins:"Outside scope"};
  assert(await radio("growth").isChecked());
  assert.deepEqual(await relevant(), {...outside,growth:"Direct · Supports"});
  assert.deepEqual(await page.locator(".rule-labels").allTextContents(),
    ["Measurement","MeaningContext","Meaning","Context"]);
  assert.equal(await page.locator(".endpoint-list li:visible").count(), 1);
  const excluded = page.locator(".excluded summary");
  await excluded.press("Enter");
  assert.equal(await page.locator(".endpoint-list li:visible").count(), 6);
  await radio("growth").press("ArrowRight");
  assert.equal(await page.locator(".excluded li:visible").count(), 5);
  await excluded.press("Space");
  assert.equal(await page.locator(".endpoint-list li:visible").count(), 1);
  assert.deepEqual(await relevant(), {...outside,basins:"Indirect"});
  await radio("establishment").press("ArrowRight");
  await page.reload();
  assert(await radio("coexistence").isChecked());
  assert.deepEqual(await relevant(), {...outside,lakes:"Direct · Neutral",plots:"Direct · Neutral"});
  assert.equal(await page.locator(".endpoint-list li:visible").count(), 2);
  await page.locator('.endpoint-list [data-inspect="plots"]').click();
  assert.match(await page.innerText(".panel-study"), /Within-lake survey/);
  const highlights = page.getByRole("checkbox",{name:"Highlights"});
  await highlights.press("Space");
  assert(await page.locator(".paper-pixels g").first().isHidden());
  await highlights.press("Space");
  assert(await page.locator(".paper-pixels g").first().isVisible());
  await page.getByRole("button",{name:"Full excerpt"}).press("Enter");
  assert(await page.locator(".source-page svg").isVisible());
  assert(await page.locator("#source-region").evaluate(el =>
    el.scrollWidth > el.clientWidth && document.activeElement === el));
  await page.getByRole("button",{name:"Key values"}).click();
  assert(await page.locator("#source-region").evaluate(el => el.scrollWidth === el.clientWidth));
  assert.match(await page.locator(".primary-evidence a").first().getAttribute("href"), /#page=3$/);
  await page.click('#panel [data-key="H"]');
  assert.match(await page.innerText(".detail-text"), /native-rich patches/);
  await page.keyboard.press("Escape");
  assert.equal(await page.locator('select[data-study="capers"]:visible').inputValue(), "lakes");
  await page.goBack();
  await page.locator('input[value="establishment"]:checked').waitFor();
  assert.deepEqual(await relevant(), {...outside,basins:"Indirect"});
  assert.deepEqual(errors,[]);
  success = true;
});
