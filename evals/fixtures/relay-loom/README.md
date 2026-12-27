# Loom

A queue keeps one print order. The panel calls Queue.press(action). It returns a list of label numbers sent to the printer. A fresh order has three labels numbered 1 through 3. Print sends exactly the next unpaid label and stays running until the last one, which completes the order. Pause freezes a running order. Continue resumes it without printing. Cancel ends a running or paused order permanently. Other actions in any state do nothing.

At every panel change the kiosk replaces the saved order with Queue.save(), passes it through JSON and recreates Queue(saved) on the next visit. An operator may reopen an old ticket with only "sent", a count from 0 through 3. Completed and cancelled work stays closed. Every saved order retains "sent" for the old reporting tool. The action names are lowercase. The single-line counter heading is title.txt.
