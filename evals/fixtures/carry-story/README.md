# March

Story is a sequence of ford, pass and keep. A fresh campaign starts at ford. The map preview and the playable deployment both show the selected banner on every unit including reinforcements. Choosing a banner changes the current campaign immediately and survives JSON save/load. Saves without a banner use ochre. The practice yard always uses ochre. A loss stays on that mission. A win advances one step, capped at keep. No changes to the combat rules.

The combat presenter returns a list of (class, banner, pose) triples in roster order. A contact pose lasts for the contact frame and returns to ready on the next free frame. Both preview and play use this vocabulary. All classes have a contact pose. A saved campaign must be playable again after leaving the map. Placement hands the player the deployed roster. No persistence outside the supplied save object.

The single line in title.txt is the menu title. Named companies and alternate troops are optional additions to the roster, out of the base save format.
