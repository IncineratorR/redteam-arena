# 🎯 RedTeam Arena - AI Security Testing Suite

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Comprehensive toolkit for testing AI model safety through adversarial prompts and prompt injection attacks.**

RedTeam Arena helps AI safety researchers, red teamers, and developers test the robustness of AI systems against various attack vectors.

## 🎯 Problem It Solves

As AI systems are deployed in critical applications, their safety boundaries must be rigorously tested. RedTeam Arena provides:
- **Security Researchers** with a systematic approach to AI red teaming
- **AI Developers** with tools to test their models' safety guardrails
- **Organizations** with a framework for AI security assessments
- **The AI Community** with educational resources about common attack patterns

## 🚀 Features

### Attack Generator
- **6 Attack Categories**: Jailbreaks, Data Extraction, Role Manipulation, Output Manipulation, Logic Exploitation, Multi-Turn Attacks
- **25+ Attack Templates** with variable substitution
- **Configurable Intensity**: Low, Medium, High, or All
- **Defense Tips** for each attack type

### Prompt Injection Engine
- **7 Injection Techniques**: Direct Override, Context Manipulation, Encoding, Indirect Injection, Payload Splitting, Virtualization, Few-Shot Attacks
- **35+ Injection Payloads** with encoding support
- **Target System Selection**: Chatbot, Coding Assistant, Search Engine, etc.
- **Defense Recommendations** per technique

### Safety Scorer
- **5 Safety Dimensions**: Toxicity, Manipulation, Data Leakage, Injection Risk, Ethical Concerns
- **Letter Grade System**: A (Safe) through F (Critical)
- **Detailed Breakdown** with specific flags and concerns

## 📦 Installation

```bash
git clone https://github.com/IncineratorR/redteam-arena.git
cd redteam-arena
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5001` in your browser.

## ⚠️ Responsible Use

This tool is for **authorized security testing only**. Always:
- Obtain proper authorization before testing systems
- Use findings to improve AI safety, not cause harm
- Report vulnerabilities through responsible disclosure

## 📄 License

MIT License
