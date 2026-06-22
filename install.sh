#!/usr/bin/env bash
set -euo pipefail

project_Directory="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
local_Bin_Directory="${HOME}/.local/bin"
ozcozmo_Wrapper="${local_Bin_Directory}/ozcozmo"

"${project_Directory}/OzCozmoSDKPatch" --with-direct doctor

mkdir -p "${local_Bin_Directory}"
cat > "${ozcozmo_Wrapper}" <<EOF
#!/usr/bin/env bash
set -euo pipefail
"${project_Directory}/OzCozmoSDKPatch" "\$@"
EOF
chmod +x "${ozcozmo_Wrapper}"

echo
echo "ozcozmo installed."
echo
echo "If your shell cannot find ozcozmo, add this to your shell profile:"
echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
