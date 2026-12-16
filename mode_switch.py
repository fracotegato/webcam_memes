"""Switch effect while running: the camera and the OBS output stay open.

Keys inside any effect window: N next effect, B previous effect, 1-3 pick one directly
(Meme, Gojo, Sukuna). None of these keys is used by the effects themselves.
"""
import pyvirtualcam

MODE_ORDER = ('meme', 'gojo', 'sukuna')


class ModeSession:
    """Owns what survives a switch (camera, OBS output); each effect owns the rest."""

    def __init__(self, modes=MODE_ORDER):
        self.modes = tuple(modes)
        self.requested = None
        self.capture = self.virtual = None

    def acquire(self, camera_opener, width, height, fps, failure):
        """Return (capture, pending_frame, virtual), opening each only the first time."""
        pending = None
        if self.capture is None:
            self.capture, pending = camera_opener(0)
        if self.virtual is None:
            try:
                self.virtual = pyvirtualcam.Camera(width=width, height=height, fps=fps,
                                                   fmt=pyvirtualcam.PixelFormat.BGR, backend='obs')
            except Exception as error:
                raise RuntimeError(failure) from error
        return self.capture, pending, self.virtual

    def target_for(self, key, current):
        if ord('1') <= key <= ord('9'):
            index = key-ord('1')
            target = self.modes[index] if index < len(self.modes) else None
        elif key in (ord('n'), ord('b')) and current in self.modes:
            step = 1 if key == ord('n') else -1
            target = self.modes[(self.modes.index(current)+step) % len(self.modes)]
        else:
            return None
        return target if target != current else None

    def handle_key(self, key, current):
        """True when the key asks for another effect: the caller leaves its loop."""
        target = self.target_for(key, current)
        if target is None:
            return False
        self.requested = target
        print(f'[Memes] Switching effect: {current} -> {target}')
        return True

    def take_request(self):
        target, self.requested = self.requested, None
        return target

    def close(self):
        for owner, name in ((self.capture, 'release'), (self.virtual, 'close')):
            if owner is not None:
                try:
                    getattr(owner, name)()
                except Exception:
                    pass
        self.capture = self.virtual = None
