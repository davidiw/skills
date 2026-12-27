# Marquee

The lobby runs an animated strip of cards. preview.frame and the controller's screen.show both take a show name and an elapsed millisecond count, starting at zero. The signed show book in shows.json defines the card order and the duration of each card. Playback repeats continuously. Each tick belongs to exactly one card. The controller rebuilds the screen when the operator picks another show and is free to seek. The two displays must match the show book at every tick.

The old burn-in and booth demos passed. Staff occasionally see an extra flash when watching longer reels. Repair playback in the Python modules. Keep the public signatures, show book, and the ability to seek without replaying past ticks. Run python3 smoke.py.
