"""해시 테이블(개별 체이닝) 테스트. 실행: make test"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hash_table import HashTable, LinearProbingHashTable, horner_hash  # noqa: E402


class TestHornerHash(unittest.TestCase):
    def test_matches_topic_08(self):
        # 주제 08 "문자열 해싱"의 표와 같은 값이어야 한다.
        self.assertEqual(horner_hash("stop", 97), 9)
        self.assertEqual(horner_hash("spot", 97), 49)
        self.assertEqual(horner_hash("post", 97), 49)

    def test_same_every_run(self):
        # 내장 hash()와 달리 실행할 때마다 같아야 한다.
        self.assertEqual(horner_hash("https://www.yonsei.ac.kr", 1000003),
                         horner_hash("https://www.yonsei.ac.kr", 1000003))

    def test_range(self):
        for key in ["", "a", "https://example.com/" + "x" * 500]:
            self.assertTrue(0 <= horner_hash(key, 13) < 13)


class TestHashTable(unittest.TestCase):
    def test_put_get(self):
        t = HashTable()
        t.put("a", 1)
        t.put("b", 2)
        self.assertEqual(t.get("a"), 1)
        self.assertEqual(t.get("b"), 2)
        self.assertIsNone(t.get("c"))
        self.assertEqual(len(t), 2)

    def test_update_does_not_grow(self):
        t = HashTable()
        t.put("a", 1)
        t.put("a", 9)
        self.assertEqual(t.get("a"), 9)
        self.assertEqual(len(t), 1)

    def test_contains(self):
        t = HashTable()
        t.put("a", 1)
        self.assertIn("a", t)
        self.assertNotIn("b", t)

    def test_collisions_share_a_chain(self):
        # spot과 post는 M=97에서 같은 칸(49)이다. 새 키가 리스트 맨 앞에 온다.
        t = HashTable(capacity=97, max_load=None)
        t.put("spot", 1)
        t.put("post", 2)
        self.assertEqual(t.find("post"), (2, 1))
        self.assertEqual(t.find("spot"), (1, 2))

    def test_missing_key(self):
        t = HashTable(capacity=97, max_load=None)
        self.assertEqual(t.find("stop"), (None, 0))  # 빈 칸: 비교한 노드 0개
        t.put("spot", 1)
        t.put("post", 2)
        self.assertEqual(t.find("tops"), (None, 0))  # tops는 3번 칸
        self.assertIsNone(t.get("opts"))

    def test_fixed_table_goes_past_load_1(self):
        t = HashTable(capacity=3, max_load=None)
        for i in range(10):
            t.put(f"k{i}", i)
        self.assertEqual(t.capacity, 3)
        self.assertAlmostEqual(t.load_factor, 10 / 3)
        for i in range(10):
            self.assertEqual(t.get(f"k{i}"), i)

    def test_resize_keeps_all_keys(self):
        t = HashTable(capacity=4, max_load=1.0)
        for i in range(1000):
            t.put(f"key{i}", i)
        self.assertEqual(len(t), 1000)
        self.assertLessEqual(t.load_factor, 1.0)
        for i in range(1000):
            self.assertEqual(t.get(f"key{i}"), i)


class TestLinearProbingHashTable(unittest.TestCase):
    def test_same_interface(self):
        t = LinearProbingHashTable(capacity=7, max_load=None)
        t.put("a", 1)
        t.put("b", 2)
        t.put("a", 9)
        self.assertEqual(t.get("a"), 9)
        self.assertEqual(t.get("b"), 2)
        self.assertIsNone(t.get("missing"))
        self.assertEqual(len(t), 2)

    def test_collision_moves_to_next_slot(self):
        t = LinearProbingHashTable(capacity=97, max_load=None)
        t.put("spot", 1)
        t.put("post", 2)
        self.assertEqual(horner_hash("spot", 97), 49)
        self.assertEqual(t.find("spot"), (1, 1))
        self.assertEqual(t.find("post"), (2, 2))

    def test_wraps_from_last_slot_to_zero(self):
        t = LinearProbingHashTable(capacity=5, max_load=None)
        keys = []
        candidate = 0
        while len(keys) < 3:
            key = f"wrap-{candidate}"
            if horner_hash(key, 5) == 4:
                keys.append(key)
            candidate += 1
        for value, key in enumerate(keys):
            t.put(key, value)
        occupied = [i for i, item in enumerate(t.slots()) if item is not None]
        self.assertEqual(occupied, [0, 1, 4])
        self.assertEqual(t.probe_indices(keys[2]), [4, 0, 1])

    def test_full_table_reports_failure(self):
        t = LinearProbingHashTable(capacity=3, max_load=None)
        for i in range(3):
            t.put(f"k{i}", i)
        self.assertEqual(t.find("absent")[1], 3)
        with self.assertRaises(OverflowError):
            t.put("fourth", 4)

    def test_resize_keeps_all_keys(self):
        t = LinearProbingHashTable(capacity=4, max_load=0.7)
        for i in range(500):
            t.put(f"key{i}", i)
        self.assertLessEqual(t.load_factor, 0.7)
        for i in range(500):
            self.assertEqual(t.get(f"key{i}"), i)


if __name__ == "__main__":
    unittest.main()

