import unittest

from ev_gtm.ui.state import initialize_state, select_city, select_product


class UIStateTests(unittest.TestCase):
    def test_upstream_change_invalidates_downstream_state(self):
        state = {}
        initialize_state(state)
        select_city(state, "C001", object())
        select_product(state, "P001", object())
        state["channel_result"] = object()
        state["proposal"] = "proposal"
        select_city(state, "C002", object())
        self.assertIsNone(state["selected_product_id"])
        self.assertIsNone(state["channel_result"])
        self.assertIsNone(state["proposal"])


if __name__ == "__main__":
    unittest.main()

