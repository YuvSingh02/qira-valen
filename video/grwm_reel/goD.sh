#!/usr/bin/env bash
cd /workspace; while ! grep -q ALLC1 wa2/grwm/wanqB.log; do sleep 1; done; python3 -B qira-valen/video/grwm_reel/wanqB.py s17,s20,s14,s18,s13 >> wa2/grwm/wanqB.log 2>&1; echo ALLD1 >> wa2/grwm/wanqB.log
