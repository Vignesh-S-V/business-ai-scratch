# Data collection and licensing policy

## Rules

- Do not scrape a site simply because its pages are publicly readable.
- Use official APIs, bulk data downloads, and dataset-hosted downloads where available.
- Before downloading, record exact dataset version, URL, retrieval date, licence, attribution, commercial-use permission, redistribution rules, and any privacy constraints.
- Do not ingest personal data, credentials, private company data, or sensitive records without a valid basis and explicit authorization.
- Do not commit raw data, scraped corpora, company files, model weights, or checkpoints to Git.
- Keep an immutable source manifest and content hashes for every downloaded file.
- Keep training, validation, and test splits separate; prevent near-duplicate leakage.
- Dataset host platforms do not grant a blanket licence over everything they host.

## Initial source choices

- World Bank open datasets: useful for reproducible macroeconomic indicators; verify each dataset page because CC BY 4.0 is a default, not a universal licence for all third-party material.
- India OGD: useful for India-specific public information; check each resource and use Government Open Data License - India attribution rules.
- Spider: useful as a text-to-SQL benchmark; verify package contents and share-alike obligations before commercial model training.
- Wikipedia: broad English/Tamil coverage, but share-alike and GFDL/CC terms require explicit review before using in a distributed commercial model.
- SEC EDGAR: use for live facts retrieval with a descriptive User-Agent and low request rate; do not treat public access as blanket permission to redistribute all filing text.
- Stack Exchange and BIRD: disabled in the default corpus until licence and commercial-use review is complete.

## Model-training legal gate

A dataset can be useful for evaluation without being approved for training. The approval status must be set per dataset version and intended use. Obtain qualified legal review before distributing model weights trained on share-alike or mixed-rights corpora.
