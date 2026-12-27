from desk import preview
from tour import open_session

assert preview([1, 4, 6, 12], 4) == [4, 6, 12]
assert open_session({})([dict(name='A', input='radio', levels=[2, 10])]) == [('A', [10])]
