#!/bin/bash
# Kaggle CLI with the token from tools.env (the token is never printed)
export KAGGLE_API_TOKEN="$(grep '^KAGGLE_API_TOKEN=' /root/.secrets/tools.env | cut -d= -f2-)"
exec /root/rename/.venv/bin/kaggle "$@"
