import unittest
from voice.voice_commands import parse_voice_command
class VoiceCommandTests(unittest.TestCase):
    def test_commands(self):
        cases={"create a circle":"CIRCLE","draw a rectangle":"RECT_EXTRUDE","make a cut":"CUT","unlock":"UNLOCK","lock controls":"LOCK","clear pending command":"CLEAR","execute":"EXECUTE","stop listening":"STOP_LISTENING"}
        for phrase, expected in cases.items():
            with self.subTest(phrase=phrase): self.assertEqual(parse_voice_command(phrase), expected)
    def test_unknown(self): self.assertIsNone(parse_voice_command("hello Jarvis"))
if __name__ == "__main__": unittest.main()
