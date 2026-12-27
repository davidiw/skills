from device import Device


def check(render):
    roster = {'color': 'red'}
    gpu = Device([True])
    render(gpu, roster, dict(roster), 'red', True)
    return ('sidebar', 'red') in gpu.paint
