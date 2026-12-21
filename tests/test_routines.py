from __future__ import annotations

from game_harness import CommonTests, GameTestCase, frame


CHARACTER_SELECT = frame([
    ((790, 492), (216, 89, 60)), ((817, 447), (253, 215, 156)),
    ((1140, 426), (112, 141, 183)), ((967, 603), (235, 223, 205))])
VERSUS = frame([
    ((529, 97), (95, 50, 41)), ((1368, 114), (64, 73, 118)), ((934, 863), (231, 226, 214))])
ORANGE = (222, 126, 86)
BLUE = (136, 145, 238)
DIVIDERS = [((890, 108, 902, 112), (240, 220, 180)), ((1018, 108, 1030, 112), (240, 220, 180))]
P1_MARKERS = [((891, 88, 902, 104), ORANGE), ((891, 114, 902, 124), ORANGE)]
P2_MARKERS = [((1018, 88, 1029, 104), BLUE), ((1018, 114, 1029, 124), BLUE)]
FULL_HEALTH = [((275, 68, 300, 80), (200, 50, 50)), ((1635, 68, 1660, 80), (50, 100, 200))]


class AvatarTests(CommonTests, GameTestCase):
    game = "avatar"

    def _hud(self, p1_markers=0, p2_markers=0, full_health=False):
        boxes = DIVIDERS + P1_MARKERS[:p1_markers] + P2_MARKERS[:p2_markers]
        return frame(boxes=boxes + FULL_HEALTH if full_health else boxes)

    def _start_match(self):
        self.poll(CHARACTER_SELECT)
        self.assertEqual(self.payload["state"], "character_select")
        first, second = self.names.characters[:2]
        self.read_text.side_effect = [[first], [second], ["Tag One"], ["Tag Two"]]
        self.poll(VERSUS)
        self.read_text.side_effect = None
        self.assertEqual(self.payload["state"], "loading")
        self.assertEqual([p["character"] for p in self.players], [first, second])
        self.assertEqual([p["name"] for p in self.players], ["Tag One", "Tag Two"])
        self.poll(self._hud(full_health=True))
        self.assertEqual(self.payload["state"], "in_game")

    def test_match_from_character_select_to_game_end(self):
        self._start_match()
        self.poll(self._hud(1, 0), times=self.routines.MARKER_STREAK)
        self.assertEqual(self.rounds(), [1, 0])
        self.poll(self._hud(2, 0), times=self.routines.MARKER_STREAK)
        self.assertEqual(self.rounds(), [2, 0])
        self.assertEqual([p["games"] for p in self.players], [1, 0])
        self.assertEqual(self.payload["state"], "game_end")

    def test_brief_marker_flash_is_ignored(self):
        self._start_match()
        self.poll(self._hud(0, 2), times=self.routines.MARKER_STREAK - 1)
        self.assertEqual(self.rounds(), [0, 0])

    def test_markers_are_ignored_without_the_hud(self):
        self._start_match()
        self.poll(frame(background=ORANGE), times=5)
        self.assertEqual(self.rounds(), [0, 0])

    def test_new_game_keeps_the_set_score(self):
        self._start_match()
        self.poll(self._hud(0, 2), times=self.routines.MARKER_STREAK)
        self.clock += 60
        self.poll(self._hud(full_health=True))
        self.assertEqual(self.payload["state"], "in_game")
        self.assertEqual(self.rounds(), [0, 0])
        self.assertEqual([p["games"] for p in self.players], [0, 1])
