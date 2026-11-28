# Third-party models

Run `make menagerie-setup` from the workspace root. This clones the official repository into `third_party/mujoco_menagerie/` (ignored by Git). Models are used directly from that checkout; check each individual model license before redistribution. The clone is not bundled with this workspace. Record `make menagerie-version` alongside results; use `MENAGERIE_REF=<commit SHA>` for a reproducible initial checkout. An existing checkout is not automatically updated.
