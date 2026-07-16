# Initial plan: html-outline

## [x] 1. Build, test, package, and document the HTML extractor (completed)

- Implement a dependency-free streaming HTML parser that extracts heading levels/text and anchor link targets deterministically.
- Support text and JSON output, standard input, concise input errors, and a read-only contract.
- Add unittest coverage, package a `html-outline` command, document it, and verify an installed command.
