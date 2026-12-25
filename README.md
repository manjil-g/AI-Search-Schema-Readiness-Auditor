# AI Search & Schema Readiness Auditor

A shop lists a card for **£185**. Its structured data says **£210**. Both prices are easy to extract. Which one should a search engine trust?

I'm building this auditor to help website owners find gaps and contradictions between what people see on a page and what software can read. Each finding will show the evidence, where it came from and a practical fix.

**Status — design stage.** The first milestone is [AUD-001, the offline HTML evidence extractor](https://github.com/manjil-g/AI-Search-Schema-Readiness-Auditor/issues/1). The application, API and test suite are still to come.

[Architecture](#architecture) · [Scoring](#scoring-and-coverage) · [Data model](#data-model) · [Project board](https://github.com/users/manjil-g/projects/1) · [Development](#development)

## Example finding

Suppose both prices refer to the same product variant, currency and offer. This is the kind of report I want the auditor to produce.

| Evidence | Observation |
| --- | --- |
| Page | `/shop/cards/limited-print` |
| Visible price | £185 beside the main purchase button |
| JSON-LD | `Product.offers.price` is `210.00` and `priceCurrency` is `GBP` |
| Finding | The two sources disagree. A related product lower down the page also costs £210. |
| Suggested fix | Check which variant the template reads, use the same offer for both prices and run the audit again. |

If the auditor cannot match the offer to the selected variant, it should flag the comparison for review. A price on a recommended item alone is insufficient evidence of a mismatch.

## Architecture

The diagrams describe the proposed design. The Python library will work on saved pages first, so the web application can reuse the same extraction and checking logic.

[Overview](#system-overview) · [Extraction](#offline-evidence-extraction) · [Classification](#page-classification) · [Checks](#selecting-checks) · [Site audit](#running-a-site-audit) · [Scoring](#scoring-and-coverage) · [Storage](#data-model)

### System overview

Choose a single URL or a site audit. A single-page audit keeps the submitted path. A site audit starts with that page and discovers other pages on the same site, with an initial limit of 100 pages.

```mermaid
flowchart TD
    UI["TypeScript dashboard"] -->|URL and scope| API["FastAPI"]
    API -->|Queue audit| W["Audit worker"]
    W --> B{"Crawl allowed?"}
    B -->|Yes| E["Fetch and extract"]
    B -->|No| X["Record restriction"]
    E --> V["Classify and check"]
    X --> R["Findings and scores"]
    V --> R
    R --> DB[("PostgreSQL")]
    DB -->|Report and history| API
    API -->|Progress and results| UI
```

The TypeScript and Tailwind CSS dashboard will use FastAPI to submit audits and retrieve reports. A background worker will run the crawl so the user can leave the page and return to the report.

### Offline evidence extraction

**AUD-001 stops here.** It takes a URL and raw HTML. It makes no network requests and returns observations with their sources. This lets a test reproduce the same page even after the live site changes.

```mermaid
flowchart TD
    URL["Page URL"] --> Path["Path segments"]
    HTML["Saved HTML"] --> DOM["Visible page elements"]
    HTML --> Scripts["JSON-LD blocks"]
    Scripts --> Parse{"Block parses?"}
    Parse -->|Yes| Data["Decoded data"]
    Parse -->|No| Err["Error and block index"]
    DOM --> Context["Values and surrounding elements"]
    Path --> Evidence["Page evidence"]
    Context --> Evidence
    Data --> Evidence
    Err --> Evidence
```

| Test page | Evidence worth keeping |
| --- | --- |
| Product with no JSON-LD | URL segments, main price, currency, SKU and purchase controls |
| Sold-out product | Stock message and disabled purchase control |
| Category grid | Repeated item cards, their prices and quick-add buttons |
| Article mentioning a price | The surrounding paragraph and the absence of a purchase form |
| Mixed JSON-LD blocks | The valid blocks and a separate error for each malformed block |

### Page classification

A shop may publish articles alongside product pages. The classifier uses evidence from the URL and HTML to decide what each page is for. It must still recognise a product when the very markup being audited is missing.

```mermaid
flowchart TD
    P["Path and navigation"] --> H["Weigh page evidence"]
    D["Main content and controls"] --> H
    R["Repeated cards and links"] --> H
    H --> C{"Confidence?"}
    C -->|High| K["Use likely page type"]
    C -->|Medium| X{"More evidence resolves it?"}
    C -->|Low| U["Unknown type"]
    X -->|Yes| K
    X -->|No| U
    K --> T["Core and relevant checks"]
    U --> G["Core checks and review flag"]
```

One product might have several sizes and prices. A grid with twelve unrelated items is a different case. Test those cases before choosing confidence thresholds. **Classification confidence** describes certainty about the page type. It contributes no points to readiness.

### Selecting checks

The website category tells the auditor what matters to the owner. The page type determines which checks apply. An article on a retailer's site can qualify for article checks while a product page on that same site qualifies for offer checks.

```mermaid
flowchart TD
    E["Page evidence"] --> C["Core checks"]
    T["Page type"] --> A{"Applicable checks"}
    S["Site category"] --> A
    A --> P["Product offers"]
    A --> N["News and articles"]
    A --> B["Business services"]
    A --> SA["SaaS plans"]
    C --> F["Findings with sources"]
    P --> F
    N --> F
    B --> F
    SA --> F
```

| Scope | Questions to answer |
| --- | --- |
| Core | Can the relevant crawler access this path? Is the main content identifiable? Does the JSON-LD parse and agree with the page? |
| E-commerce | Do price, currency and availability describe the selected variant? |
| News and articles | Can a reader identify the headline, author and publication date? |
| Business services | Are the service, provider and service area clear? |
| SaaS | Can a reader match features and billing intervals to the correct plan? |

Evaluate `robots.txt` rules per crawler and path. Record `llms.txt` as an observation. Its absence carries no automatic penalty. A later experiment will compare structured LLM extractions with hand-labelled examples before using them in reports.

### Running a site audit

Each page can finish independently. The worker saves progress as it goes and calculates the final score once discovery ends and every scheduled page has a result or has exhausted its retries.

```mermaid
sequenceDiagram
    participant C as Dashboard
    participant A as FastAPI
    participant W as Worker
    participant D as PostgreSQL
    C->>A: POST /audits
    A->>D: Save scope and create audit
    A-->>W: Queue audit ID
    A-->>C: 202 Accepted with audit ID
    par Process pages
        loop Each scheduled page
            W->>W: Fetch, extract and check
            W->>D: Save findings or fetch outcome
        end
    and Show progress
        C->>A: GET /audits/{id}
        A->>D: Read current counts
        D-->>A: Completed, pending and skipped
        A-->>C: Status and coverage
    end
    W->>D: Store final score and coverage
    C->>A: GET /audits/{id}/results
    A->>D: Read completed audit
    D-->>A: Findings and scores
    A-->>C: Report with suggested fixes
```

The crawler should limit concurrency per host, cap response sizes and apply timeouts. Each destination, including a redirect, must be validated before fetching. The report should show which URLs the worker skipped and why.

## Scoring and coverage

The proposed report has one headline score, a breakdown by page group and a separate coverage measure. The score describes how consistently a site exposes information. It cannot predict whether an AI service will rank or cite the site.

```mermaid
flowchart TD
    Check["Check outcome"] --> State{"Can we score it?"}
    State -->|Pass or fail| Page["Score applicable checks"]
    State -->|Inconclusive| Gap["Record a coverage gap"]
    State -->|Not applicable| Skip["Exclude from the calculation"]
    Page --> Group["Average within each page group"]
    Group --> Weight["Apply versioned weights"]
    Weight --> Report["Report with evidence"]
    Gap --> Report
    Skip --> Report
```

**Worked example.** An agency has four core pages averaging 92.5 and 96 blog posts averaging 40. Giving every page an equal vote produces **42.1**. Grouping pages lets the owner see how much each group affects the result.

| Page group | Pages | Mean | Example weight | Contribution |
| --- | ---: | ---: | ---: | ---: |
| Business pages | 4 | 92.5 | 80% | 74 |
| Blog posts | 96 | 40 | 20% | 8 |
| **Overall** | **100** | | **100%** | **82 / 100** |

These weights illustrate the calculation. A publisher may give articles more weight. Save the rule version with each audit so a change to the formula is visible in the history.

If 90 of 100 scheduled pages return analysable HTML, page coverage is **90%**. A timeout leaves the page's content unknown. A confirmed crawler restriction can still be a finding in its own right. If no applicable checks can be evaluated, show **insufficient evidence** and withhold the score.

## Data model

Each audit represents one run against a website. Store the scope and scoring version on the run, the evidence on its pages and the outcome of each check in a finding. PostgreSQL columns support comparisons across runs. JSONB preserves evidence whose shape varies by page type.

```mermaid
erDiagram
    USERS ||--o{ WEBSITES : owns
    WEBSITES ||--o{ AUDITS : records
    AUDITS ||--o{ AUDIT_PAGES : includes
    AUDIT_PAGES ||--o{ AUDIT_FINDINGS : yields
    AUDITS ||--o{ AUDIT_SCORES : summarises

    USERS {
        uuid id PK
    }
    WEBSITES {
        uuid id PK
        uuid user_id FK
        text origin
        text category
    }
    AUDITS {
        uuid id PK
        uuid website_id FK
        text start_url
        text scope
        text status
        text scoring_version
        timestamp created_at
    }
    AUDIT_PAGES {
        uuid id PK
        uuid audit_id FK
        text url
        text fetch_status
        text page_type
        jsonb evidence
    }
    AUDIT_FINDINGS {
        uuid id PK
        uuid page_id FK
        text rule_key
        text outcome
        text recommendation
    }
    AUDIT_SCORES {
        uuid id PK
        uuid audit_id FK
        text page_group
        decimal score
        decimal weight
    }
```

## Development

Clone the repository and inspect the first milestone with GitHub CLI.

```sh
git clone git@github.com:manjil-g/AI-Search-Schema-Readiness-Auditor.git
cd AI-Search-Schema-Readiness-Auditor
gh issue view 1
```

Start with the [offline extractor](https://github.com/manjil-g/AI-Search-Schema-Readiness-Auditor/issues/1). A useful first test compares a product page with a category page where both show a price and an add-to-basket button. The evidence needs to preserve what each button belongs to.

Follow [the project board](https://github.com/users/manjil-g/projects/1) for active work and [CLAUDE.md](./CLAUDE.md) for the development and pull request workflow.
