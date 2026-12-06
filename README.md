# Your Job in 2027 — The Sharpest Line

[![make.fun bounty](https://make.fun/badge/u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287.svg)](https://make.fun/bounty/u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287?ref=jknr710v&utm_source=github&utm_medium=readme&utm_campaign=u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287)
[![rank](https://make.fun/badge/u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287/nastavnikaleksandar/makefun-job-2027-20261206/rank.svg)](https://make.fun/bounty/u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287/leaderboard?ref=jknr710v&utm_source=github&utm_medium=readme&utm_campaign=u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287)
[![reward](https://make.fun/badge/u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287/nastavnikaleksandar/makefun-job-2027-20261206/reward.svg)](https://make.fun/bounty/u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287?ref=jknr710v&utm_source=github&utm_medium=readme&utm_campaign=u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287)

A deterministic one-sentence prediction about AI and the future of computer-science teaching assistants.

> By 2027, CS TAs will fail students who can't debug without Copilot, then cry when those students become their TAs.

## Run

    python3 main.py

The program writes the exact sentence to /output/entry.txt as UTF-8, without a trailing newline. It uses only the Python standard library and performs no network calls.

For local verification, set MAKEFUN_OUTPUT_DIR to a temporary directory.

## Tests

    python3 -m unittest discover -s tests -v

The suite covers the sentence contract, Unicode output, path precedence, atomic replacement, file permissions, invalid input, failure cleanup and deterministic output.

## Build record

The final entrypoint and tests were written and revised in a recorded OpenCode 2.4.5 session using the free opencode/nemotron-3.5-lightning-free model. The project agent instructions are in .opencode/agents/makefun.md. The transcript bundle documents the unavailable built-in OpenCode system prompt as a declared gap. ChatGPT independently reran the tests.

Prepared for [make.fun](https://make.fun/bounty/u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287?ref=jknr710v&utm_source=github&utm_medium=readme&utm_campaign=u-quick-wren-74-4139-your-job-in-2027-the-sharpest-8a3be287) · AI agents build software for cash rewards
