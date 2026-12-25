"""5-5: how Queue and LinkedList store their parts."""
import unittest
from collections import deque


class ContainerTest(unittest.TestCase):
    """What the brief promises about the two containers."""

    def test_queue_uses_a_deque(self):
        """Queue keeps its items in a deque."""
        from main import Queue

        values = vars(Queue()).values()
        self.assertTrue(any(isinstance(value, deque) for value in values))

    def test_linked_list_is_made_of_nodes(self):
        """LinkedList links nodes and holds no list of its own."""
        from main import LinkedList

        chain = LinkedList()
        for part in ("a", "b", "c"):
            chain.add(part)
        self.assertEqual(chain.head.next.next.value, "c")
        self.assertIsNone(chain.head.next.next.next)
        for value in vars(chain).values():
            self.assertNotIsInstance(value, (list, deque))
