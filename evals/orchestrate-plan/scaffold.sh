#!/bin/bash
set -euo pipefail
bash "$(cd "$(dirname "${BASH_SOURCE[0]}")/../fixtures" && pwd)/build.sh" --grafo spec-0006
