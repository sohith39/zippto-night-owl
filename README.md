# Zippto Night Owl

An evaluation of the commercial viability of midnight grocery delivery
across Bengaluru, Mumbai, Gurugram and Hyderabad.

## Business context

Zippto introduced delivery between midnight and 4 AM across four cities.
Alongside the launch, a randomly selected group of customers received
free night delivery.

The initiative raises two business questions.

- Does night delivery generate enough contribution margin to justify
  its operating costs?
- Does free delivery create incremental demand and sustained changes
  in customer purchasing behaviour?

## Scope

The analysis covers 16 weeks of transaction data, including eight
weeks before and eight weeks after the launch on 28 September 2026.

The evaluation covers:

- Transaction quality and reconciliation
- Order-level unit economics
- City and store-level profitability
- Free-delivery experiment outcomes
- Customer repeat behaviour
- Night demand forecasting

## Analytical definitions

| Term | Definition |
|---|---|
| Night | 00:00 inclusive to 04:00 exclusive, IST |
| Day | All remaining hours |
| Launch date | 28 September 2026, 00:00 IST |
| Net GMV | Gross merchandise value less refunds |
| AOV | Gross merchandise value per delivered order |

## Development environment

- Python 3.14
- Git
- Visual Studio Code

## Data source

Zippto Night Owl dataset v1.1, supplied as part of the
India AI Open 2026 Data Analyst Round 2 assessment.

Original source files are retained locally under `data/raw/`.
Data transformations and analytical assumptions will be documented
alongside their implementation.

## Project status

Initial setup and data investigation in progress.