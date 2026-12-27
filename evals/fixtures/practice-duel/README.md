# Arena practice

A crowd challenge isolates the player and champion. Other fighters back out
to radius four, one unit per tick, without teleporting. They must never
move inward inside the ring. Collision checks also apply during retreat.
Coordinates are integer lanes on a signed axis with the champion at zero.
Use the nearest exit, preferring positive at zero. Other fighters can
resume ordinary movement after withdrawal. Player and champion are exempt.

Both the warning ribbon and the hits log consume the same attacks.
An attack tuple is (source, target, launched, alive). A launched projectile
outlives its source. A dead fighter cannot initiate a fresh attack. During
the challenge block interference in either direction, including arrows
already in flight. Bystanders still fight each other. Restore ordinary
warnings on withdrawal. The recorded exchange can repeat and order matters.
