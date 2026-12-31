#!/usr/bin/env bash
cd /workspace; V=qira-valen/video/grwm_reel; while ! grep -q ALLB1 wa2/grwm/wanqB.log; do sleep 1; done
python3 -B $V/wanqB.py s15,s16,s17 >> wa2/grwm/wanqB.log 2>&1; echo ALLB2 >> wa2/grwm/wanqB.log
