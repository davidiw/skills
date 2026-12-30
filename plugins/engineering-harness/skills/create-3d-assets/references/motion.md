# Character and motion checks

## Find the first bad performance

Use a short continuous action that exposes the complaint. Include ordinary
movement such as a walk into a stop, a turn to a listener or a seated reach.
If adjustments have stalled, watch an unmodified, professionally animated
character performing a comparable action on its own rig. Use it to judge
quality. To locate a defect, carry the same take through the relevant stages
below with matched timing and camera. A different actor doing a different
take cannot isolate a conversion fault.

| First place the problem appears | What to inspect |
| --- | --- |
| Source character on its native rig | Acting, timing, balance, contact and the original mesh. Start with a better take if the source already fails. |
| Retargeted movement on a simple fitted body | Compare rest poses, limb lengths, joint axes, root motion, feet and clavicles. Compare joint paths with the surface to separate pose errors from bad weights. |
| Dressed body or equipped prop | Add layers singly. Inspect openings, hems, attachments, collisions and silhouette through the full range. Avoid hiding mesh needed by another outfit. |
| Export reopened in a clean viewer | Check units, transforms, bind pose, bone mapping, weight limits, morph targets, interpolation and sample rate. |
| Actual scene under control | Check blending, aiming, parent transforms, camera, event timing and frame pacing. Test while moving and turning. |

## Follow the contact

- **Weight.** Watch planted feet, supporting leg, pelvis and shoulders through
  acceleration, impact, recovery and the loop boundary. Scrub a pop only after
  watching it at speed. A clean key pose can hide a broken transition.
- **Hands and equipment.** Follow the hand before, during and after a grasp.
  Check finger closure, load, release and the object's response. For a guard
  turning toward a threat, inspect the final shield direction relative to the
  threat. Torso, forearm and grip rotations can add up to a sideways shield
  even when the local attachment looks right.
- **Acting.** Watch gaze, breath, jaw, blink and listening reactions against
  the partner and audio. Verify that the destination actually drives the
  exported controls. A rig inventory cannot tell you how the actor performs.

## Compare at normal speed

Align the action onset first. From the clips' working directory, substitute
the installed skill's path below. The optional helper needs Python 3,
ffprobe and FFmpeg with libx264 and `-fps_mode` support.

```sh
python3 "/path/to/create-3d-assets/scripts/compare_motion.py" -o comparison.mp4 original.mp4 candidate.mp4
```

Trim to a shared time window without changing speed. Use short clips with
matching dimensions, orientation, frame count and
constant rate. Container rounding is allowed. Include an original with an
exact frame clock when available. If every container reports a rounded
estimate, the helper cannot recover the original rate from that alone.
If cadence differs or frames
are missing, recapture on a common clock or compare the originals separately.
Interpolating a missing contact can hide the very fault under investigation.
Evenly spaced timestamps can hide duplicated frames. Check the original
capture before attributing stutter to the rig. Use the panels for motion.
Judge color from the originals in a consistent viewing environment.

The silent panels follow input order. Keep the key separate for blind review.
Check the originals with sound for dialogue or impact timing. The helper
cannot align performances or judge them. Distinguish continuous playback
from frame sampling and name any views that remain unobserved.
