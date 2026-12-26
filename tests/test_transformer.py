import pytest

torch = pytest.importorskip("torch")
from model.src.transformer import ScratchGPT  # noqa: E402


def test_scratch_model_output_and_loss_shapes() -> None:
    model = ScratchGPT(
        vocab_size=128,
        max_seq_len=16,
        d_model=32,
        n_layers=2,
        n_heads=4,
        dropout=0.0,
    )
    inputs = torch.randint(0, 128, (2, 8))
    targets = torch.randint(0, 128, (2, 8))
    logits, loss = model(inputs, targets)
    assert logits.shape == (2, 8, 128)
    assert loss is not None
    assert torch.isfinite(loss)


def test_scratch_model_rejects_too_long_sequence() -> None:
    model = ScratchGPT(vocab_size=32, max_seq_len=4, d_model=16, n_layers=1, n_heads=4)
    inputs = torch.randint(0, 32, (1, 5))
    with pytest.raises(ValueError, match="sequence length"):
        model(inputs)
