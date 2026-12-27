from device import Fault


def recreate(roster):
    return dict(roster)


def preview(gpu, draft):
    gpu.tint = draft['color']
    gpu.prepare()
    gpu.viewport = 'inset'
    try:
        for _ in range(2):
            gpu.base()
            if gpu.model():
                return True
    except Fault:
        pass
    gpu.icon(draft['color'])
    return False


def render(gpu, roster, draft, assigned, placing):
    shown = preview(gpu, draft)
    gpu.badge('sidebar', assigned)
    if placing:
        gpu.badge('placement', roster['color'])
    return shown
