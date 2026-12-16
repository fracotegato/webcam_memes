import unittest
from contextlib import ExitStack
from itertools import count
from unittest.mock import Mock, patch

import cv2
import numpy as np

import mode_switch
import run3
import webcam_domains as app
from mode_switch import ModeSession
from test_webcam_domains import BlockedAnalysis, ImmediateAnalysis

ALL = ('meme', 'gojo', 'sukuna')


class KeyTests(unittest.TestCase):
    def test_digits_pick_and_n_b_cycle_with_wrap(self):
        s = ModeSession()
        self.assertEqual(s.target_for(ord('2'), 'meme'), 'gojo')
        self.assertEqual(s.target_for(ord('3'), 'meme'), 'sukuna')
        self.assertEqual(s.target_for(ord('n'), 'sukuna'), 'meme')
        self.assertEqual(s.target_for(ord('b'), 'meme'), 'sukuna')

    def test_same_mode_missing_slot_and_effect_keys_do_nothing(self):
        s = ModeSession()
        self.assertIsNone(s.target_for(ord('1'), 'meme'))
        self.assertIsNone(s.target_for(ord('9'), 'meme'))
        for key in (0, 255, ord(' '), ord('v'), ord('r'), ord('m'), ord('f'), ord('q'), 27):
            self.assertFalse(s.handle_key(key, 'gojo'))
        self.assertIsNone(s.take_request())

    def test_request_is_taken_once(self):
        s = ModeSession()
        with patch('builtins.print'):
            self.assertTrue(s.handle_key(ord('n'), 'meme'))
        self.assertEqual(s.take_request(), 'gojo')
        self.assertIsNone(s.take_request())


class SharedIOTests(unittest.TestCase):
    def test_camera_and_output_open_once_and_close_with_the_session(self):
        capture, virtual = Mock(), Mock()
        opener = Mock(return_value=(capture, 'first'))
        s = ModeSession()
        with patch.object(mode_switch.pyvirtualcam, 'Camera', return_value=virtual) as camera:
            first = s.acquire(opener, 96, 54, 30, 'fail')
            second = s.acquire(opener, 96, 54, 30, 'fail')
            self.assertEqual(first, (capture, 'first', virtual))
            self.assertEqual(second, (capture, None, virtual))  # the first frame is handed out once
            opener.assert_called_once_with(0)
            camera.assert_called_once()
            capture.release.assert_not_called()
            s.close()
        capture.release.assert_called_once()
        virtual.close.assert_called_once()

    def test_output_failure_keeps_the_message(self):
        with patch.object(mode_switch.pyvirtualcam, 'Camera', side_effect=OSError('busy')):
            with self.assertRaisesRegex(RuntimeError, 'mensaje'):
                ModeSession().acquire(Mock(return_value=(Mock(), None)), 96, 54, 30, 'mensaje')


class MainLoopTests(unittest.TestCase):
    def test_main_runs_requested_effects_in_turn_and_closes_the_session(self):
        seen = []

        def meme(session):
            seen.append('meme')
            session.requested = 'sukuna'

        def domain(mode, opener, *, session, **options):
            seen.append(mode)
            return 5

        with patch.object(app, 'choose_effect', return_value='meme'), \
             patch.object(run3, 'run_meme_webcam', side_effect=meme), \
             patch.object(app, 'run_domain_webcam', side_effect=domain), \
             patch.object(ModeSession, 'close') as close:
            self.assertEqual(run3.main(), 5)
        self.assertEqual(seen, ['meme', 'sukuna'])
        close.assert_called_once()

    def test_no_selection_opens_nothing(self):
        with patch.object(app, 'choose_effect', return_value=None), \
             patch.object(run3, 'run_meme_webcam') as meme, \
             patch.object(app, 'run_domain_webcam') as domain:
            self.assertIsNone(run3.main())
        meme.assert_not_called()
        domain.assert_not_called()


class LoopTests(unittest.TestCase):
    def test_meme_loop_leaves_on_switch_key_keeping_camera_and_output(self):
        frame = np.full((90, 160, 3), 30, np.uint8)
        capture, virtual, face, hands = Mock(), Mock(), Mock(), Mock()
        capture.read.return_value = (True, frame.copy())
        virtual.device = 'OBS Virtual Camera'
        session = ModeSession()
        with ExitStack() as stack:
            stack.enter_context(patch('builtins.print'))
            stack.enter_context(patch.object(run3, 'LatestAnalysis', BlockedAnalysis))
            stack.enter_context(patch.object(run3, 'FramePacer'))
            stack.enter_context(patch.object(run3, 'load_meme', return_value=frame))
            stack.enter_context(patch.object(run3, 'open_camera', return_value=(capture, None)))
            stack.enter_context(patch.object(run3.mp_vision.FaceLandmarker, 'create_from_options', return_value=face))
            stack.enter_context(patch.object(run3.mp_vision.HandLandmarker, 'create_from_options', return_value=hands))
            stack.enter_context(patch.object(mode_switch.pyvirtualcam, 'Camera', return_value=virtual))
            for name in ('namedWindow', 'resizeWindow', 'destroyAllWindows', 'imshow', 'setMouseCallback'):
                stack.enter_context(patch.object(run3.cv2, name))
            stack.enter_context(patch.object(run3.cv2, 'waitKey', side_effect=(0, ord('n'), ord('q'))))
            run3.run_meme_webcam(session=session)
        self.assertEqual(session.take_request(), 'gojo')
        self.assertEqual(virtual.send.call_count, 2)
        face.close.assert_called_once()
        hands.close.assert_called_once()
        capture.release.assert_not_called()
        virtual.close.assert_not_called()
        session.close()
        capture.release.assert_called_once()
        virtual.close.assert_called_once()

    def test_domain_loop_leaves_on_switch_key_keeping_camera_and_output(self):
        import vanish_sound
        frame = np.full((90, 160, 3), 100, np.uint8)
        capture, virtual, sound, segmenter, recognizer = Mock(), Mock(), Mock(), Mock(), Mock()
        capture.read.return_value = (True, frame.copy())
        virtual.device = 'OBS Virtual Camera'
        session = ModeSession()
        analysis = Mock()
        analysis.latest.return_value = None
        opener = Mock(return_value=(capture, frame.copy()))
        with ExitStack() as stack:
            stack.enter_context(patch('builtins.print'))
            stack.enter_context(patch.object(app, 'create_domain_analyzer', return_value=analysis))
            stack.enter_context(patch.object(app, 'FramePacer'))
            stack.enter_context(patch.object(vanish_sound, 'VanishSound', return_value=sound))
            stack.enter_context(patch.object(mode_switch.pyvirtualcam, 'Camera', return_value=virtual))
            stack.enter_context(patch.object(app.time, 'monotonic', side_effect=count(0, .1).__next__))
            for name in ('namedWindow', 'resizeWindow', 'destroyAllWindows', 'setMouseCallback', 'imshow'):
                stack.enter_context(patch.object(app.cv2, name))
            stack.enter_context(patch.object(app.cv2, 'getWindowProperty', return_value=1))
            stack.enter_context(patch.object(app.cv2, 'waitKey', side_effect=[0, ord('3'), ord('q')]))
            self.assertEqual(app.run_domain_webcam('gojo', opener, width=160, height=90, session=session), 0)
        self.assertEqual(session.take_request(), 'sukuna')
        self.assertEqual(virtual.send.call_count, 2)
        analysis.close.assert_called_once()
        sound.close.assert_called_once()
        capture.release.assert_not_called()
        virtual.close.assert_not_called()
        session.close()
        capture.release.assert_called_once()
        virtual.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()
