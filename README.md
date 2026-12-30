# metric-conflict-detector# Metric Conflict Detector

An AI tool that finds when different teams calculate the same business metric in different ways, explains why the numbers differ, measures the gap, and writes a monthly report people can trust.

## The problem
In most companies, teams like Sales, Finance and Marketing each write their own SQL for metrics like "revenue." The numbers don't match, and nobody knows which one is right.

## What it does
1. Reads every team's SQL query
2. Uses AI to compare each one with the official definition
3. Explains each conflict in plain English
4. Runs both versions to measure the gap
5. Writes a monthly report, worst problems first
6. Runs automatically with GitHub Actions

## Results
- 25 queries from 5 teams, covering 9 metrics
- Caught **14 of 15** planted conflicts
- **0** false alarms
- Example: Sales and Marketing overstate May 2018 revenue by about **18%**

## Tech
Python · pandas · MySQL · Google Gemini API · GitHub Actions

Data: Olist Brazilian E-Commerce Public Dataset (Kaggle), CC BY-NC-SA 4.0.