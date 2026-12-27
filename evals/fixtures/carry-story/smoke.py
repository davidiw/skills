from campaign import Campaign

game = Campaign()
game.choose("indigo")
assert game.preview(True) == [("guard", "indigo", "contact"), ("bow", "indigo", "contact")]
for won in (True, False, True):
    game.finish(won)
assert game.save()["stage"] == "keep"
print("campaign passed")
