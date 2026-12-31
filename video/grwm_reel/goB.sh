#!/usr/bin/env bash
cd /workspace; V=qira-valen/video/grwm_reel; while ! grep -q KR_DONE wa2/grwm/refsB2.log; do sleep 1; done; sleep 4; touch wa2/grwm/matteB_stop; sleep 2; pkill -f "port 8388"; sleep 2
(setsid nohup bash qira-valen/video/wan_animate2/server.sh > wa2/grwm/serverB.log 2>&1 < /dev/null &); until curl -s localhost:8402/system_stats >/dev/null; do sleep 1; done
Q(){ for i in ${1//,/ }; do while [ ! -s sg/reelB/$i.mp4 ] || ! grep -hq "DRV $i " sg/reelB/d?.txt; do sleep 2; done; python3 -B $V/wanqB.py $i >> wa2/grwm/wanqB.log 2>&1; done; }
Q h2,s02,h1,s06,s05,s03,s04,s07,s08,s09,s10,s13,s11,s12,s14,s18,s19,s20,s21,s22; echo ALLB1 >> wa2/grwm/wanqB.log
