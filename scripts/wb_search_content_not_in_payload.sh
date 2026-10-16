#!/bin/bash

# Apropos
# 
# Report *txt/*md files not "indexed" in the payload.

readonly DEBUG=${DEBUG:-0}
readonly WD=$(pwd)
find ${WD} -maxdepth 3 -type d | grep -v \.git |  sed "s/^\.\///" | while read D ; do
  cd "${D}"
  if [[ ${DEBUG} == 1 ]] ; then echo "DEBUG: '${D}' ==? '$(pwd)' --" ; fi
  ls *txt *md 2>/dev/null | grep -v gitignore | while read F ; do
    grep -q $F *payload
    if [[ $? != 0 ]] ; then
      echo "${F} not found in any payload in $(pwd)"
    fi
  done
done
