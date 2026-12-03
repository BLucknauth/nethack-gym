# Third-party source and notices

## NetHackDS / NetHack

Repository: https://github.com/fancypantalons/nethackds
Pinned commit: b9b1dff60b45f29af43c5d9c4318ff608724f516
Source: `_vendor/nethack_ds/`
License: `_vendor/nethack_ds/dat/license` (NetHack General Public License).
The root LICENSE reproduces that license. Preserve upstream per-file notices.
The original README points to a newer replacement repository; this package
intentionally uses the pinned legacy source compatible with its build patches.

`build.py` creates a disposable desktop build copy. `bridge.c`, extracted engine
functions, and `modern.inc` interact with/derive from the NetHack codebase.
The build supplies modification notices on patched source files.

## GnollHack

Repository: https://github.com/hyvanmielenpelit/GnollHack
Supplied unchanged source references and original notices:
`_vendor/gnollhack_reference/`.
License: `_vendor/gnollhack_reference/LICENSE.md`.
Snapshot/archive hash: `_vendor/gnollhack_reference/PROVENANCE.json`.
The supplied snapshot does not identify an exact Git commit; none is invented.
`modern.inc` adapts resurrection/healing and scoring behavior from the files
identified in its header. The reference source files are not compiled.

## Release contents

Keep these notices, all bundled licenses, and the source/provenance records with
source and binary package distributions. Runtime compilation copies the engine
license and GnollHack license into the native runtime directory. These notes
document the supplied code; they do not replace the license texts.
