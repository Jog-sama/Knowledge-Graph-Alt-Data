# Dataset Write-Up Format

## Alternative Data Lab — for everyone curating datasets

This is the format every dataset write-up should follow. One file per dataset, same shape every time. This is what keeps the whole system working — mismatched formats break the graph and confuse the search.

Save each one as: `dataset-id.json` (e.g. `epa-aqs.json`)

Every write-up has **three sections**, in this order:

1. **Graph Info** — the facts that get turned into the web of connections (the knowledge graph).

2. **Knowledge Content** — the written explanation that powers question-answering.

3. **Safety & Quality** — flags and notes that keep the platform honest.

---

## Section 1: Graph Info

These fields become the dataset's connections in the graph — so getting the format right here matters most.

**Important formatting rule: anywhere a field can have more than one value, use a list (square brackets), not one string with semicolons.** This keeps the graph-building process clean and error-free.

| Field                         | What to put                                                                                                                                                   | Example                                                                            |
|-----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------|
| dataset_id                    | A short nickname, lowercase, no spaces, use hyphens                                                                                                           | "epa-aqs"                                                                          |
| name                          | The full, real name of the dataset                                                                                                                            | "EPA Air Quality System (AQS)"                                                     |
| description                   | One or two sentences: what is this data?                                                                                                                      | "Hourly and daily ambient air pollution measurements from US regulatory monitors." |
| source_name                   | Who publishes it                                                                                                                                              | "US Environmental Protection Agency"                                               |
| source_url                    | Direct link to the dataset or its homepage                                                                                                                    | "https://www.epa.gov/aqs"                                                          |
| domains                       | Topic area(s) — a list, use ONLY approved words from the Vocabulary List                                                                                      | ["Infrastructure & Environment", "Air Quality"]                                    |
| geographies                   | Place(s) it covers — a list                                                                                                                                   | ["United States"]                                                                  |
| data_types                    | What kind of data it is — a list, from the Vocabulary List                                                                                                    | ["Sensor / Observational"]                                                         |
| use_cases                     | What someone could actually use it for — a list                                                                                                               | ["Public-health signal tracking", "Industrial-activity proxy"]                     |
| update_frequency              | Pick exactly ONE from: Real-time / Daily / Weekly / Monthly / Quarterly / Annual / Irregular / Static                                                         | "Daily"                                                                            |
| access_method                 | Pick exactly ONE from: API / Bulk Download / Web Scrape / Manual Request / Subscription                                                                       | "API"                                                                              |
| cost                          | Pick exactly ONE from: Free / Freemium / Paid                                                                                                                 | "Free"                                                                             |
| coverage_start / coverage_end | Time range covered (use "Present" if ongoing)                                                                                                                 | "1980" / "Present"                                                                 |
| geographic_granularity        | How zoomed-in the location detail is                                                                                                                          | "Monitor point / county"                                                           |
| temporal_granularity          | How zoomed-in the time detail is                                                                                                                              | "Hourly"                                                                           |
| format                        | File type(s) available — a list                                                                                                                               | ["API", "CSV"]                                                                     |
| license                       | The usage rules/license                                                                                                                                       | "Public domain (US Government)"                                                    |
| content_access_tier           | Pick exactly ONE: "live_api" (real-time API exists), "bulk_file" (CSV/Parquet download only), or "documentation_only" (no practical way to pull live content) | "live_api"                                                                         |

---

## Section 2: Knowledge Content

This is the written explanation. It's what the AI reads from to answer student questions — write it clearly enough that a student with no background could follow it.

| Field                | What to put                                                                                           |
|--------------------|-----------------------------------------------------------------------------------------------------|
| overview             | 2–3 paragraphs: what this data really is, how it's collected, why it exists                           |
| whats_inside         | The main fields/columns/tables someone would find                                                     |
| how_to_access        | Step-by-step instructions to actually get the data                                                    |
| example_uses         | A list of 1–3 short, realistic examples of how a student might use this                               |
| gotchas              | Honest warnings — sparse coverage, reporting lag, selection bias, anything that could mislead someone |
| sample_query_or_code | A short example (a sample API call, or a line of code), if applicable — optional                      |
| faq                  | A list of question-and-answer pairs students commonly ask                                             |

---

## Section 3: Safety & Quality

| Field         | What to put                                                                                             |
|-------------|-------------------------------------------------------------------------------------------------------|
| ethical_flags | Any privacy/sensitivity concerns, or "None". Example: "Vessel-level data — aggregate before publishing" |
| quality_notes | Anything about the data's reliability worth knowing                                                     |
| curator       | Your name                                                                                               |
| last_verified | The date you checked the link/access still works                                                        |

---

## A filled-in example (copy this shape exactly)

```json
{
  "graph_info": {
    "dataset_id": "epa-aqs",
    "name": "EPA Air Quality System (AQS)",
    "description": "Hourly and daily ambient air pollution measurements from US regulatory monitors.",
    "source_name": "US Environmental Protection Agency",
    "source_url": "https://www.epa.gov/aqs",
    "domains": ["Infrastructure & Environment", "Air Quality"],
    "geographies": ["United States"],
    "data_types": ["Sensor / Observational"],
    "use_cases": ["Public-health signal tracking", "Industrial-activity proxy"],
    "update_frequency": "Daily",
    "access_method": "API",
    "cost": "Free",
    "coverage_start": "1980",
    "coverage_end": "Present",
    "geographic_granularity": "Monitor point / county",
    "temporal_granularity": "Hourly",
    "format": ["API", "CSV"],
    "license": "Public domain (US Government)",
    "content_access_tier": "live_api"
  },

  "knowledge_content": {
    "overview": "The EPA Air Quality System collects and stores air pollution data from monitoring stations across the United States. It covers pollutants like PM2.5, ozone, and nitrogen dioxide, and is the backbone of US air quality reporting and regulation.",
    "whats_inside": "Pollutant concentration readings, monitor site locations, timestamps, and quality-assurance flags.",
    "how_to_access": "Register for a free API key at aqs.epa.gov/aqsweb/documents/data_api.html, then query by state, county, or monitor site.",
    "example_uses": [
      "Tracking PM2.5 spikes near industrial areas as a proxy for factory activity.",
      "Studying the relationship between air quality and public health outcomes by county."
    ],
    "gotchas": "Monitor coverage is sparse in rural areas. Validated (final, quality-checked) data can lag 3–6 months behind preliminary readings.",
    "sample_query_or_code": "GET https://aqs.epa.gov/data/api/dailyData/byCounty?email=...&key=...&param=88101&bdate=20260101&edate=20260107&state=37&county=063",
    "faq": [
      {"q": "Is this real-time?", "a": "Preliminary readings appear with a short delay; fully validated data takes months."},
      {"q": "Do I need to pay for an API key?", "a": "No, registration is free."}
    ]
  },

  "safety_and_quality": {
    "ethical_flags": "None",
    "quality_notes": "Long, well-established history but uneven geographic coverage.",
    "curator": "Jane Doe",
    "last_verified": "2026-07-06"
  }
}
```

---

## Three rules to keep everyone consistent

1. **Anywhere a field can have more than one value, use a list** — square brackets `[ ]`, each value in quotes, separated by commas. Never join multiple values into one string with semicolons.

2. **Categorizing fields (domains, data_types, update_frequency, access_method, cost)** must use words from the shared Vocabulary List — don't invent your own wording, even if it seems equivalent. This is what lets the graph correctly connect datasets that share a topic.

3. **Every field gets filled in.** If something truly doesn't apply, write `"None"` or `"N/A"` rather than leaving it blank — an empty field looks like a mistake, not a deliberate choice.
