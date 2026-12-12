import unittest

import torch

from src.train.model1 import masked_loss


class TrainingTests(unittest.TestCase):
    def test_excluded_pixels_have_zero_gradient(self):
        logits = torch.zeros((2, 2), requires_grad=True)
        target = torch.tensor([[True, False], [True, False]])
        eligible = torch.tensor([[True, True], [False, False]])
        loss = masked_loss(logits, target, eligible)
        loss.backward()
        assert logits.grad is not None
        self.assertLess(logits.grad[0, 0], 0)
        self.assertGreater(logits.grad[0, 1], 0)
        self.assertEqual(logits.grad[1].tolist(), [0, 0])
