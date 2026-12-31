#!/usr/bin/env bash
cd /workspace; while ! grep -q ALLB2 wa2/grwm/wanqB.log; do sleep 1; done; python3 -B qira-valen/video/grwm_reel/wanqB.py h2 >> wa2/grwm/wanqB.log 2>&1; echo ALLB3 >> wa2/grwm/wanqB.log
