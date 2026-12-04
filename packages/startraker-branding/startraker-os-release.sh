#!/bin/sh
# Identidade Startraker: os-release e lsb-release (os pacotes filesystem/lsb-release
# restauram os originais a cada atualização; este script roda logo depois pelo hook).
cat > /usr/lib/os-release <<'OS'
NAME="Startraker Linux"
PRETTY_NAME="Startraker Linux @CODENAME@"
ID=startraker
ID_LIKE=arch
BUILD_ID=rolling
VERSION="@CODENAME@"
VERSION_ID=rolling
VERSION_CODENAME=@CODENAME_LC@
ANSI_COLOR="38;2;255;59;79"
HOME_URL="https://github.com/ugoneiva/startraker"
DOCUMENTATION_URL="https://github.com/ugoneiva/startraker/tree/main/docs"
SUPPORT_URL="https://github.com/ugoneiva/startraker/issues"
BUG_REPORT_URL="https://github.com/ugoneiva/startraker/issues"
LOGO=startraker
OS
if [ -f /etc/lsb-release ]; then
  cat > /etc/lsb-release <<'LSB'
DISTRIB_ID="Startraker"
DISTRIB_RELEASE="rolling"
DISTRIB_CODENAME=@CODENAME_LC@
DISTRIB_DESCRIPTION="Startraker Linux @CODENAME@"
LSB
fi
