#!/bin/bash

# Apropos
#
# This script takes as input a directory with content (txt/md/... files)
# and verifies that a minimum payload "layout" with best-practices exits.
# similar to:
# ALL.payload
# ├─ 101.payload     <·· Important "101" content
# │  ├─ 101.txt
# └─ TODO.payload    <·· TO be DOne (to be classified) content
# │  ├─ TODO.txt 
#
#
set -e

BASE_DIR=$(pwd)

INPUT_DIR=$1
if [ ! -d ${INPUT_DIR} ] ; then
  echo "${INPUT_DIR} is not a directory"
  exit 1
fi

pushd ${BASE_DIR} 1>/dev/null # {{{
  cd ${INPUT_DIR}
  for F in "101.txt" "101.payload" "TODO.txt" "TODO.payload" "ALL.payload" ; do
    EF=${F} # EF: Effective file (path)
    # TODO:(qa) Exit if ${EF} exists but it is not a file
    if [ ! -f ${EF} ] ; then touch ${EF} ; fi
  done
  
  grep -q "101.payload"  "ALL.payload" || echo "101.payload"  >> "ALL.payload"
  grep -q "TODO.payload" "ALL.payload" || echo "TODO.payload" >> "ALL.payload"
  grep -q "TODO.txt"    "TODO.payload" || echo "TODO.txt"     >> "TODO.payload"
  grep -q "101.txt"      "101.payload" || echo "101.txt"      >> "101.payload"

popd  1>/dev/null # }}}
