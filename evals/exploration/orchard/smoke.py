from canal import LESSONS
from terminal import screen, launch
for course, crew in LESSONS.items():
    assert launch(screen(course, 'campaign'),crew)
    assert launch(screen(course, 'practice'),crew)
    assert not launch(screen(course, 'practice'),(1,0,1))
