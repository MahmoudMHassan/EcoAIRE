// This static data file also works when index.html is opened directly.
// Source keys are local to a paper. "page" is the PDF page, "where" the printed locator.
const collection = {
  version: "1.0.0",
  hypothesis: "Biotic resistance",
  prediction: "Communities with more native species should resist invasion better.",
  network: "https://v2020.hi-knowledge.org/invasion-biology/",
  networkDescription: "https://www.hi-knowledge.org/tools/hypothesis-networks",
  workbook: "https://v2020.hi-knowledge.org/invasion-biology/excel/Hi-K_Biotic_resistance.xlsx",
  sheet: "Relevant papers",
  selection: {
    habitatColumn: "AF", titleColumn: "C", yearColumn: "B", rows: "4–173", titledRows: 170,
    freshwaterOnlyRows: [7, 14, 15, 28, 56, 63, 71, 73, 94, 95, 115, 144, 158, 160, 170],
    mixedHabitatRows: [24, 86, 87, 99, 166],
    distinctByTitleAndYear: { freshwaterOnly: 14, mixedHabitat: 5 },
    multipleOutcomes: "Rows 14 and 15 describe separate outcomes for one paper. Count it once at publication level.",
    expertColumns: { stance: "E", predictor: "F", outcome: "G" },
    rationale: "Choose freshwater studies that test the same idea across distinct scales, designs and stages of invasion."
  },
  judgments: {
    Supports: "The result favors the specific prediction under the conditions tested.",
    Contradicts: "The result provides evidence in the opposite direction.",
    Neutral: "The result is inconclusive, mixed or unable to resolve the prediction."
  },
  studies: [
    {
      id: "capers",
      authors: "Robert S. Capers, Roslyn Selsky, Gregory J. Bugbee and Jason C. White",
      short: "Capers et al.",
      year: 2007,
      title: "Aquatic plant community invasibility and scale-dependent patterns in native and invasive species richness",
      journal: "Ecology 88(12), 3135–3143",
      doi: "10.1890/06-1911.1",
      pdf: "https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf",
      expert: { row: 28, stance: "Questioned", predictor: "Number of native species", outcome: "Number of exotic species" },
      conclusion: "The authors found little evidence for resistance through plant richness. Dense vegetation might limit some invaders locally.",
      sources: {
        prediction: { page: 1, where: "p. 3135", label: "Introduction", note: "Competition for space and resources could limit invasion at small scales." },
        questions: { page: 2, where: "p. 3136", label: "Research questions", note: "The authors compare the direction of the relationship within and among lakes and counties." },
        survey: { page: 2, where: "p. 3136", label: "Methods · Surveys", note: "Site selection, transects, circular plots and the five-point plant abundance scale." },
        analysis: { page: 3, where: "p. 3137", label: "Methods · Analysis", note: "Pearson correlations across scales and separate logistic regressions for presence and density." },
        counts: { page: 3, where: "p. 3137", label: "Results · Spatial scales", note: "The survey covered 103 lakes. Invasives occurred in plot samples from 60 lakes and in three additional lake inventories." },
        plots: { page: 3, where: "p. 3137", label: "Results · Within lakes", note: "The first paragraph under native–invasive correlation reports 16 negative and seven positive associations in 60 lakes. Subtracting these 23 from 60 leaves 37 inconclusive results." },
        lakeResult: { page: 4, where: "p. 3138", label: "Results · Lake totals", note: "The left column gives the unrounded lake correlation and the number of invaded lakes." },
        lakeFigure: { page: 5, where: "p. 3139", label: "Figure 2C", note: "Each point compares native and invasive species counts for a whole lake. The caption rounds r to 0.01." },
        densityTable: { page: 6, where: "p. 3140", label: "Table 1B", note: "The lower half of the table gives the six species-specific regressions for native density." },
        densityFigure: { page: 7, where: "p. 3141", label: "Figure 3A–F", note: "Panels B, C and E show declining occurrence with higher density. Panels A, D and F show no significant trend." },
        discussion: { page: 6, where: "p. 3140", label: "Discussion", note: "The authors distinguish possible resistance through vegetation density from resistance through species richness." }
      },
      conclusionSource: "discussion",
      tests: [
        {
          id: "lakes",
          name: "Lake survey",
          title: "Plant richness across lakes",
          H: {
            text: "Do lakes with more native plant species host fewer invasive ones?",
            detail: "Biotic resistance predicts a negative relationship. The authors also consider whether larger, more varied habitats can accommodate more of both groups.",
            refs: ["questions", "prediction"]
          },
          O: {
            predictor: "Native species per lake",
            outcome: "Invasive species per lake",
            detail: "The researchers inventoried submerged and floating-leaved plants. They compared total native and invasive species counts across invaded lakes using Pearson’s correlation.",
            refs: ["analysis", "survey", "lakeFigure"]
          },
          C: {
            text: "63 invaded Connecticut lakes",
            design: "Observational",
            detail: "In 2004–2005, the team surveyed 103 lakes selected nonrandomly in Connecticut, USA. They found invasive plants in 63. This comparison asks how many invaders coexist in those lakes, conditional on at least one being present.",
            refs: ["counts", "survey", "lakeFigure"]
          },
          E: {
            verdict: "Neutral",
            text: "Native and invasive plant counts showed no clear relationship.",
            detail: "The correlation was close to zero. This comparison cannot determine whether native diversity prevents the first invader from establishing. The text reports r = 0.006 and the figure rounds it to 0.01.",
            plot: { type: "correlation", label: "Pearson’s r", value: 0.006, p: "0.96", n: 63, unit: "lakes" },
            refs: ["lakeFigure", "lakeResult", "discussion"]
          }
        },
        {
          id: "plots",
          name: "Within-lake survey",
          title: "Plant richness within lakes",
          H: {
            text: "Do native-rich patches within a lake contain fewer invasive plant species?",
            detail: "If native plants occupy available niches, an inverse relationship may be most visible among neighboring plants within the same lake.",
            refs: ["prediction", "questions"]
          },
          O: {
            predictor: "Native plant species per plot",
            outcome: "Invasive plant species per plot",
            detail: "The authors calculated a Pearson correlation separately for each lake, excluding plots with no plants. They used a Bonferroni adjustment for significance.",
            refs: ["analysis", "survey"]
          },
          C: {
            text: "3 m² plots in 60 Connecticut lakes, USA",
            design: "Observational",
            detail: "The comparison covers lakes with invasive plants in transect samples. Three additional lakes with invaders found only in the wider inventory contribute to the whole-lake test.",
            refs: ["survey", "counts"]
          },
          E: {
            verdict: "Neutral",
            text: "The association varied across lakes. Most showed no clear trend.",
            detail: "Of 60 lake-specific correlations, 16 were significantly negative and seven significantly positive. The other 37 were inconclusive. The counts summarize local results and do not estimate a pooled effect.",
            plot: {
              type: "counts", label: "Within-lake correlations", unit: "lakes",
              values: [{ label: "Negative", value: 16 }, { label: "Inconclusive", value: 37 }, { label: "Positive", value: 7 }]
            },
            refs: ["plots", "counts", "discussion"]
          }
        },
        {
          id: "density",
          name: "Plant density",
          title: "Plant density and invader occurrence",
          H: {
            text: "Are individual invaders less likely to occur in dense native vegetation?",
            detail: "This related prediction concerns the abundance of native vegetation. A dense stand can consist of just one species, so density alone cannot test a richness effect.",
            refs: ["questions", "discussion"]
          },
          O: {
            predictor: "Native density rank (1–5)",
            outcome: "Presence of each invader",
            detail: "The most abundant native species set each plot’s density score, from rare to dominant. Logistic regressions related this score to the occurrence of each of six invasive plants.",
            refs: ["analysis", "survey", "densityTable"]
          },
          C: {
            text: "2,980 plots with native plants in Connecticut, USA",
            design: "Observational",
            detail: "Only sampling locations with native plants contributed to the density analysis. The separate analysis of native presence used 5,644 samples.",
            refs: ["densityTable", "analysis"]
          },
          E: {
            verdict: "Neutral",
            text: "Three of six invaders occurred less often in denser vegetation.",
            detail: "The negative associations involved Glossostigma cleistanthum, Myriophyllum heterophyllum and Najas minor. Three species showed no detectable trend. This mixed result concerns density and cannot establish a protective effect of richness.",
            plot: {
              type: "counts", label: "Response to higher density", unit: "species",
              values: [{ label: "Lower occurrence", value: 3 }, { label: "Inconclusive", value: 3 }]
            },
            refs: ["densityFigure", "densityTable", "discussion"]
          }
        }
      ]
    },
    {
      id: "gu",
      authors: "Dang E. Gu, Du Luo, Meng Xu, Guang M. Ma, Xi D. Mu, Jian R. Luo and Yin C. Hu",
      short: "Gu et al.",
      year: 2014,
      title: "Species diversity defends against the invasion of Nile tilapia (Oreochromis niloticus)",
      journal: "Knowledge and Management of Aquatic Ecosystems 414, 07",
      doi: "10.1051/kmae/2014018",
      pdf: "https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf",
      expert: { row: 71, stance: "Supported", predictor: "Number of native species", outcome: "Biomass of exotic species" },
      conclusion: "The authors interpret lower tilapia biomass in the field and lower growth in the experiment as support for biotic resistance.",
      sources: {
        theory: { page: 2, where: "07p2", label: "Introduction", note: "The authors extend resistance to the growth and biomass of invaders after establishment." },
        focus: { page: 3, where: "07p3", label: "Study aim", note: "The final paragraph before Methods identifies already established tilapia as the focus." },
        sites: { page: 3, where: "07p3", label: "Methods · Experiment 1", note: "Field sites in two river systems, survey dates and sampling effort." },
        catch: { page: 4, where: "07p4", label: "Methods · Weight ratio", note: "Tilapia catch mass divided by all fish catch mass, with a log transformation for regression. Hybrids were counted as Nile tilapia." },
        growth: { page: 4, where: "07p4", label: "Methods · Experiment 2", note: "Species combinations, outdoor mesocosms, replication, timing and the relative growth formula." },
        analysis: { page: 5, where: "07p5", label: "Methods · Growth analysis", note: "The paragraph below Figure 2 describes the one-way ANOVA and regressions for relative growth." },
        surveyResults: { page: 6, where: "07p6", label: "Results · Experiment 1", note: "The last two paragraphs before Experiment 2 report separate regressions for catch share and total mass across 16 surveys." },
        experimentResults: { page: 6, where: "07p6", label: "Results · Experiment 2", note: "Five treatment means, the ANOVA and the growth regression appear together. The paragraph gives units as grams." },
        ratio: { page: 7, where: "07p7", label: "Figure 4", note: "The vertical axis shows the natural log of tilapia’s share of total catch mass." },
        mass: { page: 7, where: "07p7", label: "Figure 5", note: "The same surveys use the total kilograms of tilapia caught as the response." },
        experiment: { page: 8, where: "07p8", label: "Figure 6", note: "The horizontal axis is total species richness. The vertical axis gives relative growth in g/g." },
        conclusion: { page: 9, where: "07p9", label: "Discussion", note: "The concluding paragraphs interpret both the field and experimental results." }
      },
      conclusionSource: "conclusion",
      tests: [
        {
          id: "growth",
          name: "Growth experiment",
          title: "Nile tilapia growth",
          H: {
            text: "Do Nile tilapia grow less when they live with more native fish species?",
            detail: "Tilapia were present in every treatment. Resistance here means limiting an invader’s performance after it has arrived.",
            refs: ["focus", "theory"]
          },
          O: {
            predictor: "Total fish species (1–5)",
            outcome: "Relative growth (g/g)",
            detail: "Treatments included tilapia alone or with one to four native species. Relative growth equals the change in mass divided by initial mass over two weeks. The authors compared treatments using ANOVA and regression.",
            refs: ["growth", "analysis", "experimentResults"]
          },
          C: {
            text: "Mesocosms in Guangdong, China",
            design: "Experimental",
            detail: "The team used seven outdoor mesocosms, each a 450 L tank with three 150 L compartments. They tested seven species combinations across five richness levels, with three replicates per combination. The two-species level included three different native companions in separate combinations.",
            refs: ["growth"]
          },
          E: {
            verdict: "Supports",
            text: "Tilapia grew less in more diverse fish communities.",
            detail: "Mean relative growth fell from 1.98 to 0.38 across the five richness levels. The manipulated treatments support growth suppression under these conditions. Species identities also varied, so a pure richness effect cannot be isolated.",
            note: "The methods define a ratio and Figure 6 uses g/g. The results paragraph says grams. We use g/g and keep the published ± values. The type of uncertainty for these means is not reported.",
            plot: {
              type: "growth", label: "Mean relative growth (g/g)", x: "Total fish species per treatment",
              values: [
                { species: 1, mean: 1.98, plusMinus: 0.11 },
                { species: 2, mean: 1.02, plusMinus: 0.27 },
                { species: 3, mean: 0.89, plusMinus: 0.19 },
                { species: 4, mean: 0.64, plusMinus: 0.09 },
                { species: 5, mean: 0.38, plusMinus: 0.05 }
              ],
              statistic: "Linear regression · R² = 0.673 · p < 0.001"
            },
            refs: ["experiment", "experimentResults", "growth", "conclusion"]
          }
        },
        {
          id: "survey",
          name: "River survey",
          title: "Nile tilapia in the catch",
          H: {
            text: "Do catches contain less Nile tilapia biomass in more diverse fish communities?",
            detail: "The field test examines the biomass of an established invader. Fishery catches provide two proxies for biomass in the rivers.",
            refs: ["focus", "theory"]
          },
          O: {
            predictor: "Fish species recorded per survey",
            outcome: "Tilapia catch share and mass (kg)",
            detail: "The authors regressed log catch share and total tilapia mass separately on observed species richness. Catch share is tilapia mass divided by the mass of all fish caught. The methods describe species counts without specifying a native-only filter.",
            refs: ["catch", "ratio", "mass"]
          },
          C: {
            text: "16 surveys at five river sites in Guangdong, China",
            design: "Observational",
            detail: "Fishery surveys covered the Pearl and Jianjiang river systems in 2011–2013. Sites were visited repeatedly. The five site averages in Figure 3 are a different aggregation.",
            refs: ["sites", "catch", "surveyResults"]
          },
          E: {
            verdict: "Supports",
            text: "Both the share and mass of tilapia fell as species counts rose.",
            detail: "Both regressions show negative associations. The catch share also depends on the mass of other fish. The field observations leave room for site differences and sampling effects.",
            plot: {
              type: "regressions", label: "Variation explained (R²)", n: 16, unit: "surveys",
              values: [
                { label: "Log catch share", value: 0.798, p: "< 0.001", direction: "Negative" },
                { label: "Catch mass", value: 0.458, p: "= 0.004", direction: "Negative" }
              ]
            },
            refs: ["ratio", "mass", "surveyResults", "conclusion"]
          }
        }
      ]
    },
    {
      id: "leprieur",
      authors: "Fabien Leprieur, Olivier Beauchard, Simon Blanchet, Thierry Oberdorff and Sébastien Brosse",
      short: "Leprieur et al.",
      year: 2008,
      title: "Fish invasions in the world’s river systems: When natural processes are blurred by human activities",
      journal: "PLoS Biology 6(2), e28",
      doi: "10.1371/journal.pbio.0060028",
      pdf: "https://journals.plos.org/plosbiology/article/file?id=10.1371/journal.pbio.0060028&type=printable",
      expert: { row: 95, stance: "Questioned", predictor: "Number of native species", outcome: "Number of exotic species" },
      conclusion: "The authors found no support for biotic resistance at the basin scale. Human activity explained much of the variation in non-native fish richness.",
      sources: {
        prediction: { page: 1, where: "p. 404", label: "Abstract", note: "The three hypotheses and the prediction about establishment in species-rich basins." },
        results: { page: 2, where: "p. 405", label: "Results", note: "The expected negative relationship was inconclusive after adjustment." },
        discussion: { page: 3, where: "p. 406", label: "Discussion", note: "The authors discuss human activity and the lack of regional support for resistance." },
        table: { page: 4, where: "p. 407", label: "Table 1", note: "Use the final row, biotic resistance. The other row for native species tests biotic acceptance with a different adjustment." },
        databases: { page: 5, where: "p. 408", label: "Methods · Databases", note: "Global coverage, complete basin checklists and the definition of self-reproducing non-native populations." },
        model: { page: 6, where: "p. 409", label: "Methods · Modelling", note: "The final model paragraph in the right column describes the six adjustment variables and the Spearman test." }
      },
      conclusionSource: "discussion",
      tests: [
        {
          id: "basins",
          name: "Basin analysis",
          title: "Fish establishment across river basins",
          H: {
            text: "Do basins richer in native fish host fewer established non-native species?",
            detail: "Biotic resistance predicts fewer established invaders in species-rich basins after differences in human activity and the environment are taken into account.",
            refs: ["prediction", "results"]
          },
          O: {
            predictor: "Native fish richness",
            outcome: "Adjusted invader richness",
            detail: "The authors modelled the number of established non-native fish species using basin area, elevation range, net primary productivity, GDP, urban land cover and population density. They compared the remaining variation (model residuals) with native richness using Spearman’s rank correlation.",
            refs: ["model", "table"]
          },
          C: {
            text: "597 river basins worldwide",
            design: "Observational",
            detail: "Of 1,055 mapped basins, 597 had the data for this analysis. An established non-native fish species had a self-reproducing population outside its historical range.",
            refs: ["databases", "table", "model"]
          },
          E: {
            verdict: "Neutral",
            text: "The adjusted relationship was weak and statistically inconclusive.",
            detail: "The estimate was slightly negative, with little evidence for a directional association. The workbook questions the hypothesis at paper level. We judge this particular test neutral because it also provides little evidence for the opposite prediction.",
            plot: { type: "correlation", label: "Spearman’s ρ", value: -0.034, p: "0.400", n: 597, unit: "basins" },
            refs: ["table", "results", "discussion"]
          }
        }
      ]
    }
  ]
};
