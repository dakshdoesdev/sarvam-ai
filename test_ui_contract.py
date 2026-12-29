"""Static and HTTP serving contract checks for splash, clean student home, Me/Settings adult mode, and skeletons."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class UiPolishContractTests(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.trail_js = (ROOT / 'trail.js').read_text(encoding='utf-8')
        self.voice_js = (ROOT / 'voice.js').read_text(encoding='utf-8')
        self.trail_css = (ROOT / 'trail.css').read_text(encoding='utf-8')
        self.voice_css = (ROOT / 'voice.css').read_text(encoding='utf-8')

    def test_splash_bootstrap_only_and_retryable(self):
        self.assertIn('id="splash"', self.html)
        self.assertIn('id="splashRetry"', self.html)
        self.assertIn('class="is-booting"', self.html)
        self.assertIn('function finishSplash()', self.trail_js)
        self.assertIn('if(booted)return', self.trail_js)
        self.assertIn('function failSplash(', self.trail_js)
        self.assertNotRegex(self.trail_js, r'finishSplash[\s\S]{0,120}setTimeout\([^,]+,\s*[1-9]\d{3}')
        self.assertIn('.splash,.splash.is-done{transition:none!important}', self.trail_css)

    def test_clean_student_home_and_adult_mode_in_settings_only(self):
        # 21:18 IST correction: NO adult editing/live-dictation card on student home.
        self.assertNotIn('adultHomeCard', self.trail_js)
        self.assertNotIn('adultHomeCard', self.voice_js)
        self.assertNotIn('Open Adult Plan', self.trail_js)
        self.assertNotIn('Open Adult Plan', self.voice_js)
        # Compact read-only assigned plan banner shown ONLY when a confirmed plan applies to selected course.
        self.assertIn('studentAssignedPlanBanner()', self.trail_js)
        self.assertIn('function studentAssignedPlanBanner()', self.voice_js)
        self.assertIn('Today’s assigned plan', self.voice_js)
        banner_match = re.search(r'function studentAssignedPlanBanner\(\)\{([\s\S]*?)\n\}', self.voice_js)
        self.assertIsNotNone(banner_match)
        banner_body = banner_match.group(1)
        self.assertNotIn('data-do="adult"', banner_body)
        self.assertNotIn('data-do="adult-live"', banner_body)
        self.assertNotIn('Live dictation', banner_body)
        # Clear Adult / Teacher mode entry lives inside Me/Settings.
        me_match = re.search(r'function me\(\)\{([\s\S]*?)\n\}', self.trail_js)
        self.assertIsNotNone(me_match)
        me_body = me_match.group(1)
        self.assertIn('Adult / Teacher mode', me_body)
        self.assertIn('no separate authenticated teacher account', me_body)
        self.assertIn('data-do="adult"', me_body)
        # Adult mode keeps Back to student view + live consent + structured controls.
        self.assertIn('← Back to student view', self.voice_js)
        self.assertIn('liveConsentOpen=true', self.voice_js)
        self.assertIn('Not measured yet', self.voice_js)
        # Course selector supports Class 10 & Class 12 side by side.
        self.assertIn('Class 10 · Maths', self.trail_js)
        self.assertIn('Class 12 · Maths (041)', self.trail_js)
        for ch in range(1, 14):
            self.assertIn(f'c12-ch{ch:02d}', self.html)
        # No duplicate Adult plan button crammed into the student voiceEntry bar
        entry_match = re.search(r'function voiceEntry\(\)\{([^}]+)\}', self.voice_js)
        self.assertIsNotNone(entry_match)
        self.assertNotIn('data-do="adult"', entry_match.group(1))

    def test_skeleton_accessibility_cancel_retry_and_reduced_motion(self):
        self.assertIn('const SKEL_DELAY=120', self.trail_js)
        self.assertIn('aria-busy="true"', self.trail_js)
        self.assertIn('aria-busy="true"', self.voice_js)
        self.assertIn('data-do="cancel-load"', self.trail_js)
        self.assertIn("'cancel-preview'", self.trail_js)
        self.assertIn("'retry-topic'", self.trail_js)
        self.assertIn("'retry-preview'", self.trail_js)
        self.assertIn('data-v="cancel-req"', self.voice_js)
        self.assertIn('data-v="retry-ask"', self.voice_js)
        self.assertIn('data-c="cancel-req"', self.voice_js)
        self.assertIn('skelShimmer', self.trail_css)
        self.assertIn('.skel{background:#ebe4d4!important;animation:none!important}', self.trail_css)
        self.assertRegex(self.trail_css, r'@media\(prefers-reduced-motion:no-preference\)\{[^}]*skelShimmer')

    def test_no_private_hostnames_or_secrets_in_frontend(self):
        for blob in (self.html, self.trail_js, self.voice_js, self.trail_css, self.voice_css):
            self.assertNotIn('.ts.net', blob)
            self.assertNotIn('sk_', blob)
            self.assertNotRegex(blob, r'[\w.+-]+@gmail\.com')


if __name__ == '__main__':
    unittest.main()
