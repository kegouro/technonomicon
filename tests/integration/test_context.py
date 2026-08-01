from pharos_technikon.context.compiler import ContextCompiler
from pharos_technikon.enums import HydrationLevel


def test_progressive_hydration(registry) -> None:
    bundle = ContextCompiler(registry).hydrate(
        "numpy.normalize_axis",
        levels=(HydrationLevel.L0, HydrationLevel.L1),
    )
    assert [item.kind for item in bundle.evidence] == ["card", "contract"]
    assert all(item.kind != "payload" for item in bundle.evidence)
