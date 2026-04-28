#!/bin/bash
export PYTHONPATH=$PYTHONPATH:.
python3 -m interfaces.cli "$@"
