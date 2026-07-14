import unittest

try:
    from streamlit.testing.v1 import AppTest
except ImportError:  # Core engine tests can still run before optional UI dependencies are installed.
    AppTest = None


@unittest.skipIf(AppTest is None, "Streamlit is not installed")
class StreamlitAppTests(unittest.TestCase):
    @staticmethod
    def _button(app, label):
        return next(button for button in app.button if button.label == label)

    def test_initial_market_ranking_page_renders(self):
        app = AppTest.from_file("03_Code/app.py", default_timeout=20)
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.title[0].value, "EV GTM Strategy Platform")
        self.assertTrue(any("Where to Play" in header.value for header in app.header))

    def test_complete_decision_chain_reaches_proposal(self):
        app = AppTest.from_file("03_Code/app.py", default_timeout=20).run()
        self._button(app, "确认市场并进入产品匹配").click().run()
        self.assertTrue(any("What to Sell" in header.value for header in app.header))
        product_choice = next(box for box in app.selectbox if box.label == "选择目标车型").value
        self._button(app, "确认车型并进入渠道策略").click().run()
        app.session_state["target_product_choice"] = product_choice
        self.assertTrue(any("How to Win" in header.value for header in app.header))
        next(box for box in app.selectbox if box.label == "品牌阶段").select("growth")
        next(box for box in app.selectbox if box.label == "渠道建设能力").select("medium")
        next(box for box in app.selectbox if box.label == "资本投入能力").select("medium")
        next(box for box in app.selectbox if box.label == "直营运营能力").select("medium")
        self._button(app, "生成渠道策略建议").click().run()
        self._button(app, "确认渠道策略并生成GTM进入方案").click().run()
        self.assertTrue(any("GTM Proposal" in header.value for header in app.header))
        self.assertTrue(any("Market Recommendation" in markdown.value for markdown in app.markdown))
        self.assertFalse(app.exception)


if __name__ == "__main__":
    unittest.main()
