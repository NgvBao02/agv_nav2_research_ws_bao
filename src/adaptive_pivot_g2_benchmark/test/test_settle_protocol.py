# Copyright 2026 Adaptive Pivot-G2 Research Team
# Licensed under the Apache License, Version 2.0

"""A callback from another topic cannot confirm another ground truth sample."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from adaptive_pivot_g2_benchmark.execution_trial import ExecutionTrial
from nav_msgs.msg import Odometry, Path
from rclpy.time import Time


def test_settle_consumes_three_new_stamps():
    node = MagicMock()
    node.get_clock().now.return_value = Time()
    node.post_action_settle_timeout = 1
    node.latest_ground_truth = Odometry()
    node.ground_truth_state_samples = []
    node.command_samples = []
    future = node._wait_result.return_value.get_result_async.return_value
    future.result.return_value = SimpleNamespace(
        status=4, result=SimpleNamespace(error_code=0))
    stamps = iter([0, 1, 1, 2, 3, 4, 5])
    calls = []

    def spin_once(n, **kwargs):
        stamp = next(stamps)
        calls.append(stamp)
        msg = Odometry()
        msg.header.stamp.sec = stamp
        msg.twist.twist.linear.x = 0.1 if stamp == 2 else 0.0
        n.latest_ground_truth = msg

    with patch('rclpy.spin_once', spin_once), patch('rclpy.spin_until_future_complete'):
        result = ExecutionTrial._execute(node, Path())
    assert result[-1]
    assert calls == [0, 1, 1, 2, 3, 4, 5]
