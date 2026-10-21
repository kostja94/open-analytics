---
title: Contributing
description: Guide changes to contracts and executable workflows
type: spec
date: 2026-10-21
---

# Contributing

Keep platform semantics in adapters and data access in transports. See [Architecture](docs/architecture.md) for module ownership.

Run python -m unittest discover -s tests -v. New transports need equivalence tests; changes to grain or metric meaning require a new contract version. Use synthetic fixtures. Do not import customer data or third-party code without checking provenance and license.
