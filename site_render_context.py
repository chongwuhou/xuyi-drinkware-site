"""Site runtime context and lazy compatibility exports.

Production rendering receives a :class:`BuildContext` explicitly. This module
no longer reads deployment files at import time. Historic names remain only
for old tests/tools and resolve lazily through the same context.
"""

from __future__ import annotations

from collections.abc import MutableMapping
from dataclasses import dataclass

from build_context import BuildContext, get_build_context


@dataclass(frozen=True)
class SiteRenderContext:
    site_config: dict
    site_origin: str
    indexing_approved: bool
    asset_version: str

    @classmethod
    def from_build_context(cls, context: BuildContext) -> "SiteRenderContext":
        return cls(
            site_config=context.site_config,
            site_origin=context.site_origin,
            indexing_approved=context.indexing_approved,
            asset_version=context.asset_version,
        )


def from_build_context(context: BuildContext) -> SiteRenderContext:
    return SiteRenderContext.from_build_context(context)


class _LazyText:
    def __init__(self, attribute: str): self.attribute = attribute
    def _value(self) -> str: return str(getattr(get_build_context(), self.attribute))
    def __str__(self): return self._value()
    def __repr__(self): return repr(self._value())
    def __bool__(self): return bool(self._value())
    def __add__(self, other): return self._value() + str(other)
    def __radd__(self, other): return str(other) + self._value()
    def __eq__(self, other): return self._value() == str(other)


class _LazyBool:
    def __init__(self, attribute: str): self.attribute = attribute
    def __bool__(self): return bool(getattr(get_build_context(), self.attribute))
    def __repr__(self): return repr(bool(self))


class _LazyMapping(MutableMapping):
    def __init__(self, attribute: str): self.attribute = attribute
    def _mapping(self): return getattr(get_build_context(), self.attribute)
    def __getitem__(self, key): return self._mapping()[key]
    def __setitem__(self, key, value): self._mapping()[key] = value
    def __delitem__(self, key): del self._mapping()[key]
    def __iter__(self): return iter(self._mapping())
    def __len__(self): return len(self._mapping())


SITE_CONFIG = _LazyMapping("site_config")
SITE_ORIGIN = _LazyText("site_origin")
INDEXING_APPROVED = _LazyBool("indexing_approved")
ASSET_VERSION = _LazyText("asset_version")


