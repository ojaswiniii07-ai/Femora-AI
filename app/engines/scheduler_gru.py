"""Cognitive Dynamic Load Scheduler — PyTorch GRU Engine.

Accepts 7-day sequences of normalized HRV, sleep architecture, temperature,
and energy metrics to classify cognitive capacity into 5 discrete windows:
0: Peak Energy
1: High Focus
2: Empathy/Meetings
3: Low Energy
4: Full Rest
"""

from typing import Dict, List, Optional, Tuple, Union
import torch
import torch.nn as nn
import numpy as np

COGNITIVE_WINDOWS: List[str] = [
    "Peak Energy",
    "High Focus",
    "Empathy/Meetings",
    "Low Energy",
    "Full Rest",
]


class CognitiveSchedulerGRU(nn.Module):
    """PyTorch GRU Neural Network for 7-day cognitive capacity classification."""

    def __init__(
        self,
        input_size: int = 7,
        hidden_size: int = 64,
        num_layers: int = 2,
        num_classes: int = 5,
        dropout: float = 0.2,
    ) -> None:
        super().__init__()
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.num_classes = num_classes

        self.gru = nn.GRU(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.fc1 = nn.Linear(hidden_size, 32)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(dropout)
        self.fc2 = nn.Linear(32, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass.

        Parameters
        ----------
        x: torch.Tensor of shape (batch_size, sequence_length=7, input_size=7)

        Returns
        -------
        torch.Tensor of shape (batch_size, num_classes=5) unnormalized logits.
        """
        # gru_out shape: (batch_size, seq_len, hidden_size)
        gru_out, _ = self.gru(x)
        # Take hidden state from final timestep
        last_step = gru_out[:, -1, :]
        out = self.fc1(last_step)
        out = self.relu(out)
        out = self.dropout(out)
        logits = self.fc2(out)
        return logits

    def predict_window(
        self,
        sequence: Union[np.ndarray, torch.Tensor],
    ) -> Dict[str, Union[str, float, List[float]]]:
        """Run inference on a single 7-day sequence tensor (shape: 7x7 or 1x7x7)."""
        self.eval()
        with torch.no_grad():
            if isinstance(sequence, np.ndarray):
                tensor_seq = torch.from_numpy(sequence).float()
            else:
                tensor_seq = sequence.float()

            if tensor_seq.dim() == 2:
                tensor_seq = tensor_seq.unsqueeze(0)  # Add batch dimension -> (1, 7, 7)

            logits = self.forward(tensor_seq)
            probs = torch.softmax(logits, dim=-1).squeeze(0).numpy()
            predicted_idx = int(np.argmax(probs))

            return {
                "window": COGNITIVE_WINDOWS[predicted_idx],
                "confidence": round(float(probs[predicted_idx]), 4),
                "probabilities": {
                    window: round(float(prob), 4)
                    for window, prob in zip(COGNITIVE_WINDOWS, probs)
                },
            }
