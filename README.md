# Renab AL Subsystem Compatibility 0.01

Experimental compatibility extension for X4 8.00 with Allectus’s Subsystem Targeting Orders 3.51. Install that mod and its dependencies separately. No files from those packages are included.

Copy `renab_al_subsystem_compat` into X4’s extensions directory and enable it in a disposable profile. It defaults to disabled. Disable and restart to roll back. This extension can affect player ships outside Fleet Doctrine.

With an explicit ship subsystem preference, Attack Enemies prioritizes eligible components. Attack Fighters can use incoming missiles and then components when no fighters are available. Missile Defence can use fighters when there are no missiles. The patch does not change a turret’s selected mode. It also forwards subsystem orders for the same target and handles an already selected surface element or module during low-attention attacks.

The original mod can still log its old failed selectors before this separate extension loads. Check compatibility again after either X4 or AL updates.

Run `python generate.py` to rebuild the XML and `./verify.ps1 -Extracted <path>` against extracted game scripts and schemas. The checker compares preexisting and merged diagnostics and counts native damage calls. Static validation does not establish in-game behavior.
