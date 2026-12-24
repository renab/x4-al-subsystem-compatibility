# Renab AL Subsystem Compatibility 0.02

Experimental compatibility extension for X4 8.00 with Allectus’s Subsystem Targeting Orders 3.51. Install that mod and its dependencies separately. No files from those packages are included.

Copy `renab_al_subsystem_compat` into X4’s extensions directory and enable it in a disposable profile. It defaults to disabled. Disable and restart to roll back. This extension can affect player ships outside Fleet Doctrine.

With an explicit ship subsystem preference, Attack Enemies prioritizes eligible components. Attack Fighters can use incoming missiles and then components when no fighters are available. Missile Defence can use fighters when there are no missiles. The patch does not change a turret’s selected mode. It also forwards subsystem orders for the same target and handles an already selected surface element or module during low-attention attacks.

The original mod can still log its old failed selectors before this separate extension loads. Check compatibility again after either X4 or AL updates.

Run `python generate.py` to rebuild the XML and `./verify.ps1 -Extracted <path>` against extracted game scripts and schemas. The checker compares preexisting and merged diagnostics and counts native damage calls. Static validation does not establish in-game behavior.

## Recovery and scope

Run `python package.py` to regenerate the patches in a temporary directory, compare them with the checked-in XML and build a verified install ZIP.

If AL finds no visible hardpoint, a player capital can use an eligible component of the requested type as its approach target. X4 still controls weapon fire. Privateer suppression orders, protected prizes and integrated mounts are excluded from this recovery. An unconfigured Fleet Doctrine wing member can inherit focus on the same primary target when its current order belongs to that group and session. An interrupted attack restores the earlier preference unless the player has since selected another one.

The isolated engine-focus exercise passed in the observer sector and remote sector. Each recorded 13 consecutive Attack samples. The first commander reverted to shields on withdrawal. The second kept a new large-weapon preference. Each unconfigured escort cleared its borrowed preference. The held escorts did not receive component targeting from this extension. These results cover order logic and candidate selection. They do not measure damage to individual components, station module hits or missile interception.

0.02 only borrows focus from a recognized, enabled Fleet Doctrine registry. Standalone targeting remains available without Fleet Doctrine. The live targeting results above are from 0.01.
