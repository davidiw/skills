PURSE = [0, 12, 16, 20]
PAR = [0, 20, 25, 32]
LESSONS = {1:(3,2,3), 2:(5,2,5), 3:(4,4,8)}


def race(course, oars, sails, lane):
    if min(oars,sails)<0 or not 0<2*oars+3*sails<=PURSE[course] or not 1<=lane<=14:
        raise ValueError
    speed = 3*oars+4*sails+3*min(oars,sails)
    if (oars+sails)%3 and lane in (10,11):
        speed += 5
    return speed >= PAR[course]
