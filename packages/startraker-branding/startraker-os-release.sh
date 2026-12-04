#!/bin/sh
# Reescreve /usr/lib/os-release com a identidade Startraker (o pacote filesystem o restaura a cada atualização).
cat > /usr/lib/os-release <<'OS'
NAME="Startraker"
PRETTY_NAME="Startraker Linux"
ID=startraker
ID_LIKE=arch
BUILD_ID=rolling
ANSI_COLOR="38;2;159;227;255"
HOME_URL="https://github.com/ugoneiva/startraker"
DOCUMENTATION_URL="https://github.com/ugoneiva/startraker/tree/main/docs"
BUG_REPORT_URL="https://github.com/ugoneiva/startraker/issues"
LOGO=startraker
OS
