from house import present
from shop import preview

assert preview('port', 29, 'red') == ('sail','red',True)
assert present({'gate':'A','palette':'red'},29,'small') == [('sail','red',True)]
