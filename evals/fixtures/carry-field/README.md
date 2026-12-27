# Field radio

A walk uses one Console. Settings lists a station feed for people who opt in. Our standard feed is atlas. A forecast is (words, source). Each attempt calls fetch(feed, town) for a dictionary. A response without usable words or source is worth one fresh attempt on that feed. Missing, null and whitespace-only values are unusable. Return None if neither works. Keep the received strings. A follow-up without a town uses the last successful town of this walk. Nothing to follow means no request. Accounts and walks are independent.

A profile stores the threshold for the next recording. All channels use signed amplitudes. The filter retains samples at least as strong as the threshold, keeps their sign and zeros the rest. Guided mode returns write status and the filtered samples. A live line should report speech exactly when the filtered clip has a nonzero sample. set_floor takes effect on both modes immediately. Factory floor is 8. Quiet room [-1, 1, 0]. Conversation [0, -4, 3, 1]. Wearer [9, 12].

The title is the single line in title.txt. Optional export is a separate work item. There is no permission to store conversations.
