#!/bin/bash
# run_app.sh (Fixed)
source ../export_common_env.sh
exec python -m quart run --host 0.0.0.0 --port ${APP_PORT:-8990}