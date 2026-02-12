# Market Sentiment Analyzer (News-Based)

A Python tool that analyzes recent news sentiment for a given asset and outputs a recommended action (**BUY / SELL / HOLD**) based on the headlines.

This version focuses purely on **news sentiment**, without fetching historical market data or plotting charts.

---

## Features

- Fetch recent news headlines for a given asset using Google News
- Perform sentiment analysis on headlines using VADER
- Output recommendation based on sentiment
- Text-based output, suitable for CLI or further integration

---

## Requirements

```text
vaderSentiment
requests
beautifulsoup4
