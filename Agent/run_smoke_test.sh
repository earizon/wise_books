#!/bin/bash

# Apropos. script "smoke-testing."  using a real
# LLM model and the llm client binary.
# Execute and manually inspect htat everything was 
# OK 
# The PRE-SETUP must be in place:
# 1. llm installed.
# 2. Env. vars with the API_KEY for the LLM active.
# 3. Credits in place if the model is not free.
# 4. Network connection
# 5. ...

# {{{
cd $(dirname $0)
mkdir tmp.gitignore
cd tmp.gitignore/
readonly BASE_DIR=$(pwd)
readonly LOG_DIR="${BASE_DIR}/LOGS.gitignore"
if [ ! -d ${LOG_DIR} ] ; then
   mkdir ${LOG_DIR}
fi
readonly OUTPUT="${LOG_DIR}/$(basename $0).$(whoami).$(date +%Y%m%d_%Hh%Mm%Ss).log"
ln -sf ${OUTPUT} link_last_log.$(basename $0).gitignore
exec 3>&1
exec 4>&2
echo "Cloning STDOUT/STDERR to ${PWD}/${OUTPUT}"
exec &> >(tee -a "$OUTPUT")
exec 2>&1
echo "message logged to file & console"
# }}}

readonly DEFAULT_WB__MODEL="mistral/mistral-small-latest"
export WB__MODEL=${WB__MODEL:-${DEFAULT_WB__MODEL}}

readonly TEST_MD="test.md"
cat << EOF > ${TEST_MD}
How and why do we design and build artificial structures and even
machines at the nanoscale using DNA, proteins, and other biological
molecules?

In this talk, explore how nanoscale machines can target individual
cancer cells and deliver drugs more effectively, as well as how
nano-antibiotics can fight resistant bacteria, and how tissues and
organs can be modified for drug discovery and transplantation.

Sonia Contera explores how nanotechnology is revolutionising medicine
in ways that will have profound effects on our health and longevity.

More profoundly, nanotech facilitates the study of biology within the
framework of physics, potentially changing not only the future of
engineering and AI, but also the way we think about life itself.


About the speaker
Sonia Contera is a physicist, working as an Associate Professor of
Biological Physics at Oxford Physics Department. She is also the
proud (and busy) mother of two little children.
...
In 2017 she was elected Chair of Scanning Probe Microscopy section of
the Royal Microscopical Society. As from 2018 she is a member of the
Advisory Committee on Science and Innovation to the Andalusian
Government (Spain).
EOF

wb_agent -v build-taxonomy
wb_agent -v tag ${TEST_MD}

cat << EOF
Smoke Test finished ---------------------------

1. Inspect otput @{$BASE_DIR}"
2. Chack that {$BASE_DIR}/${TEST_MD} was tagged

If everything failed check that your API KEY for the selected
LLM model has not expired and credits are > 0.
Default LLM model: ${DEFAULT_WB__MODEL} 
EOF

