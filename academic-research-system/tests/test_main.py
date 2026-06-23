import unittest
from unittest.mock import patch

import main


class MainTests(unittest.TestCase):
    def test_topic_can_be_entered_interactively(self):
        with patch("main.parse_args") as parse_args, patch("builtins.input", return_value="测试主题"):
            parse_args.return_value = type(
                "Args",
                (),
                {
                    "topic": None,
                    "config": "/tmp/missing.yaml",
                    "no_local_model": True,
                    "strict_model": False,
                    "no_api": True,
                    "strict_api": False,
                    "max_papers": 0,
                    "offline": True,
                    "rebuild_index": False,
                    "json_state": False,
                },
            )()
            with patch("main.build_pipeline") as build:
                state = type(
                    "State",
                    (),
                    {
                        "status": "done",
                        "papers": [],
                        "paper_analyses": [],
                        "errors": [],
                        "final_report_path": "/tmp/report.md",
                    },
                )()
                build.return_value.run.return_value = state
                self.assertEqual(main.main(), 0)
                build.return_value.run.assert_called_once_with(
                    "测试主题", offline=True, rebuild_index=False
                )


if __name__ == "__main__":
    unittest.main()
