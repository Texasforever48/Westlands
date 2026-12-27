#!/bin/bash
set -eu
cd "$(dirname "$0")"
bash build.sh
open dist/Westlands.app
