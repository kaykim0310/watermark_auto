#!/bin/bash
# get.sh <dir/name.ext> <HHMMSS_jobid>  — download one Higgsfield result
curl -sf -o "$1" "https://d8j0ntlcm91z4.cloudfront.net/user_3JXsxAsxlv1Xm6vy6G60oY09D8X/hf_20261227_$2.${1##*.}" || echo "FAIL $1"
