# LLM Evidence Verifier

A Python project that tests whether checking AI-generated claims against Wikipedia evidence improves factual accuracy while preserving correct information.

**Course:** CS388 Natural Language Processing, Fall 2026  
**Track:** Factuality and Verification  
**Status:** Milestone 1 — baseline pilot setup

## Research Question

Does checking individual claims against retrieved Wikipedia passages make AI-generated answers more accurate, and how often does verification remove correct information?

## Project Overview

The project compares two answers to the same question:

- **Baseline answer:** The model's original response, generated without retrieved evidence.
- **Verified answer:** A revised response produced after splitting the original answer into checkable claims, retrieving Wikipedia passages, and scoring how well the evidence supports each claim.

The project builds on my experience working on claim support in CodePath's PathReview project. Here, I also study how retrieving evidence and revising claims affects the final answer.

## Milestone 1 — Baseline Pilot

The pilot uses 10 questions about countries and capitals. It includes straightforward questions and questions that test distinctions such as a constitutional capital versus a seat of government.

Each question is sent to the same model in a separate request with this instruction:

> Answer in one or two sentences. If you're unsure about a fact, say so.

For each response, I record the question ID, exact prompt, model identifier, and raw answer. A separate reference key contains the expected facts and source links for scoring. The pilot is used to refine the setup before running the final evaluation on a separate question set.

### Pilot Questions

| ID | Question |
| --- | --- |
| P01 | What is the capital of Cameroon, and which city is its largest by population? |
| P02 | What is the capital of Australia, and which two cities were rivals in the debate over where to locate it? |
| P03 | What is the capital of Canada, and which province is it in? |
| P04 | What is the constitutional capital of Bolivia, and which city is the seat of its national government? |
| P05 | What is the capital of the Netherlands, and which city is the seat of its national government? |
| P06 | What is the capital of Côte d’Ivoire, and which city served as its capital immediately before it? |
| P07 | What is the capital of Nigeria, and in what year did it replace Lagos as the capital? |
| P08 | Which city became Kazakhstan’s capital in 1997, and what was that city officially called from 2019 to 2022? |
| P09 | What was the capital of Brazil immediately before Brasília, and in what year did Brasília become the capital? |
| P10 | Which city became Tanzania’s official capital in 1973, and which city was the capital immediately before it? |

## Planned Evaluation

| Measure | What it shows |
| --- | --- |
| Claim accuracy | The proportion of checkable claims that are correct before and after verification. |
| Correct claims retained | How often a correct claim from the original answer survives revision. |
| Expected facts covered | How much of the question each answer addresses correctly. |
| Verification overhead | The additional model calls or tokens used per answer. |

I will also examine cases where retrieval misses the relevant passage, the retrieved evidence is misleading, or the verifier removes a correct claim.
